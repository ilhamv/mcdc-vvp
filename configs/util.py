"""Read and resolve platform, user, and launch settings for VVP campaigns."""

import math

import yaml

from configs.platform_config import PLATFORMS

# ======================================================================================
# Campaign and suite selection
# ======================================================================================


# Global processing and cleanup visit every registered suite.
ALL_SUITES = (
    "verification/analytical/multigroup/fixed_source",
    "verification/analytical/multigroup/k_eigenvalue",
    "verification/code_to_code/multigroup/fixed_source",
    "validation/sinbad",
    "performance/serial",
    "performance/parallel",
)


# ======================================================================================
# Platform choices and task resources
# ======================================================================================


def platform_names(include_local=True):
    """Return platforms available to a launcher."""
    return ("local", *PLATFORMS) if include_local else tuple(PLATFORMS)


def parse_launch_args(parser):
    """Parse the suite options and resolve the requested hardware before submission."""
    parser.add_argument("--platform", default="local", choices=platform_names())
    parser.add_argument("--target", default="cpu", choices=("cpu", "gpu"))
    args = parser.parse_args()
    try:
        resources = platform_resources(args.platform, args.target)
    except ValueError as error:
        parser.error(str(error))
    return args, resources


def load_suite_tasks(suite_dir, platform, N_node=None):
    """Read a suite's task.yaml and apply the launch overrides."""
    with (suite_dir / "task.yaml").open() as stream:
        config = yaml.safe_load(stream)
    return resolve_task_resources(config, suite_dir, platform, N_node)


def resolve_task_resources(config, suite_dir, platform, N_node=None):
    """Resolve the node count for every configured task on the chosen platform."""
    default_nodes = 128 if suite_dir.name == "parallel" else 1
    nested = suite_dir.name in {"sinbad", "serial"}
    selected = {}
    for case, settings in config.items():
        for mode, task in (settings.items() if nested else [(None, settings)]):
            if platform == "local":
                effective = {**task, "N_node": 1}
                effective.pop("walltime", None)
            else:
                if "walltime" not in task:
                    raise ValueError(
                        f"{case}: each scheduled task must define walltime."
                    )
                nodes = task.get("N_node", default_nodes) if N_node is None else N_node
                if type(nodes) is not int or nodes < 1:
                    raise ValueError(f"{case}: N_node must be a positive integer.")
                limit = (
                    1
                    if suite_dir.name == "serial"
                    else get_platform(platform)["max_nodes"]
                )
                if nodes > limit:
                    raise ValueError(
                        f"{case}: N_node={nodes} exceeds the {limit}-node limit."
                    )
                effective = {**task, "N_node": nodes}
            if nested:
                selected.setdefault(case, {})[mode] = effective
            else:
                selected[case] = effective
    return selected


# ======================================================================================
# Platform resources and user settings
# ======================================================================================


def get_platform(name):
    """Return hardware and scheduler settings for a platform."""
    if name == "local":
        return {
            "host": "local",
            "scheduler": "local",
            "cpu_cores_per_node": 1,
            "gpus_per_node": 0,
            "max_nodes": 1,
        }
    return PLATFORMS[name]


def get_user_config(platform_name):
    """Read the account and queue for this platform."""
    try:
        from configs.user_config import USER_CONFIG
    except ModuleNotFoundError as error:
        if error.name != "configs.user_config":
            raise
        USER_CONFIG = {}

    settings = USER_CONFIG.get(platform_name, {})
    return {
        "account": settings.get("account"),
        "queue": settings.get("queue"),
    }


def get_batch_config(platform, user, dry_run=False):
    """Build the Maestro batch settings for a scheduled study."""
    if platform["scheduler"] == "local":
        return {}
    account = user.get("account")
    if account is None:
        if not dry_run:
            raise ValueError(
                f"Platform '{platform['host']}' requires an account. "
                "Create configs/user_config.py from configs/templates/user_config.py."
            )
        account = "UNCONFIGURED"
    batch = {"type": platform["scheduler"], "host": platform["host"], "bank": account}
    if user.get("queue") is not None:
        batch["queue"] = user["queue"]
    return batch


def platform_resources(platform_name, target="cpu"):
    """Use every CPU core or every GPU on each requested node."""
    platform = get_platform(platform_name)
    gpus = platform["gpus_per_node"] if target == "gpu" else 0
    if target == "gpu" and not gpus:
        raise ValueError(f"Platform '{platform_name}' has no configured GPUs.")
    return {
        "target": target,
        "ranks_per_node": gpus or platform["cpu_cores_per_node"],
        "gpus_per_node": gpus,
    }


def maestro_resources(platform, resources, nodes):
    """Request exclusive nodes and bind one MPI rank to each selected device."""
    ranks = resources["ranks_per_node"]
    run = {"nodes": nodes, "procs": nodes * ranks, "exclusive": True}
    if resources["target"] == "gpu":
        run["gpus"] = 1
        if platform["scheduler"] == "flux":
            # An exclusive inner Flux launcher would drop the -g 1 binding.
            run["exclusive"] = {"allocation": True, "launcher": False}
    if platform["scheduler"] == "lsf":
        run.update({"rs per node": ranks, "tasks per rs": 1, "cpus per rs": 1})
    return run


def mcdc_flags(target, caching=True):
    """Build MC/DC execution flags for a compiled case."""
    flags = ["--mode=numba", f"--target={target}"]
    if target == "gpu":
        flags.extend(["--gpu_state_storage=united", "--clear_cache"])
    if caching or target == "gpu":
        flags.append("--caching")
    return flags


def existing_output(path, target):
    """Prevent a resumed study from reusing results from the other target."""
    if not path.is_file():
        return False

    import h5py

    with h5py.File(path, "r") as output:
        # Verification and validation outputs predating target metadata ran on CPU.
        saved = (
            output["performance/target"].asstr()[()]
            if "performance/target" in output
            else "cpu"
        )
    if saved != target:
        raise ValueError(
            f"{path} was generated on {saved}. Move it aside before launching on {target}."
        )
    return True


# ======================================================================================
# Job walltime
# ======================================================================================


def get_task_walltime(task, walltime_override=None):
    """Validate required task hours, then apply an optional uniform override."""
    if "walltime_factor" in task:
        raise ValueError("Replace walltime_factor with required walltime in hours.")
    if "walltime" not in task:
        raise ValueError("Each task must define walltime in hours.")

    def validate(value, label):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value <= 0.0
        ):
            raise ValueError(f"{label} must be a finite number greater than zero.")
        return value

    hours = validate(task["walltime"], "Task walltime")
    if walltime_override is not None:
        hours = validate(walltime_override, "Launch walltime")
    return hours


def get_case_walltime(task, platform, walltime_override=None):
    """Format task or override hours, rounded and capped for the scheduler."""
    hours = get_task_walltime(task, walltime_override)

    # Round up to the scheduler resolution, then enforce the platform limit.
    resolution = platform["walltime_resolution_seconds"]
    max_seconds = (
        math.floor(platform["max_walltime_hours"] * 3600.0 / resolution) * resolution
    )
    walltime_seconds = math.ceil(hours * 3600.0 / resolution) * resolution
    walltime_seconds = min(walltime_seconds, max_seconds)

    # Convert seconds into the scheduler-specific walltime syntax.
    hours, remainder = divmod(walltime_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return platform["walltime_format"].format(
        hours=hours,
        minutes=minutes,
        seconds=seconds,
    )


# ======================================================================================
# Allocation metadata
# ======================================================================================


def allocation_metadata(case_nodes, ranks_per_node):
    """Record scheduled case allocations and suite totals when uniform."""
    counts = set(case_nodes.values())
    uniform = counts.pop() if len(counts) == 1 else None
    return {
        "case_nodes": case_nodes,
        "case_processes": {
            case: nodes * ranks_per_node for case, nodes in case_nodes.items()
        },
        "N_node": uniform,
        "N_process": uniform * ranks_per_node if uniform else None,
    }
