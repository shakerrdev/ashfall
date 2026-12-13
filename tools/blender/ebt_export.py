import time


def export(target, collection, settings, timeout=240):
    from EnfusionBlenderTools.core import resource_info
    from EnfusionBlenderTools.core.fbx import fbx_io
    from EnfusionBlenderTools.ebt import ebt_utils

    try:
        result = fbx_io.export_collection(target, collection, settings)
        names = [xob.resource_name for xob in result.xob_resources]
    except AssertionError as error:
        failure = error
        names = []
        deadline = time.time() + timeout
        connection = ebt_utils.get_workbench_connection_info()
        while time.time() < deadline:
            info = resource_info.XOBResourceInfo.create_from_workbench(connection, target.as_posix())
            if info.is_valid():
                collection.ebt_resource_name = info.resource_name
                names = [info.resource_name]
                break
            print("waiting for Workbench to register", target.name, flush=True)
            time.sleep(3)
        if not names:
            raise failure
    for name in names:
        print("XOB", name, flush=True)
    return names
