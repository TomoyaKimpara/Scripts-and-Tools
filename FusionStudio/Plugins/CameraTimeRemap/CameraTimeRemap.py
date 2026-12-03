# Camera Time Remap for Fusion Studio 21 / Resolve Fusion 21.
# Run as a Comp script with exactly one Camera3D selected.
import re

TRANSFORM = ["Transform3DOp." + p for p in (
    "Translate.X", "Translate.Y", "Translate.Z", "Rotate.X", "Rotate.Y", "Rotate.Z",
    "Pivot.X", "Pivot.Y", "Pivot.Z", "Scale.X", "Scale.Y", "Scale.Z",
    "UseTarget", "Target.X", "Target.Y", "Target.Z", "InvertTransform", "ScaleLock")]
CAMERA = ["PerspNearClip", "PerspFarClip", "PerspAdaptiveClip", "OrthoNearClip",
    "OrthoFarClip", "AovType", "AoV", "FLength", "PlaneOfFocus", "ApertureW",
    "ApertureH", "LensShiftX", "LensShiftY", "Stereo.EyeSeparation",
    "Stereo.ConvergenceDistance", "ImagePlaneEnabled", "ProjectionEnabled"]
ENUMS = ["Transform3DOp.Rotate.RotOrder", "ProjectionType", "Stereo.Method",
    "Stereo.Mode", "Stereo.StereoRigEye", "FilmGate", "ResolutionGateFit"]


def build_camera_time_remap(comp, source=None):
    if source is None:
        selected = list(comp.GetToolList(True).values())
        if len(selected) != 1:
            raise RuntimeError("Select exactly one imported Camera3D node.")
        source = selected[0]
    if source.ID != "Camera3D":
        raise RuntimeError("Requires Camera3D with exposed transform/lens inputs; scene-only Alembic is unsupported.")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", source.Name):
        raise RuntimeError("Rename the source using letters, numbers and underscores first.")
    for key in ("SceneInput", "Stereo.RightCamera"):
        inp = source.GetInputList().get(key)
        if inp is not None and inp.GetConnectedOutput() is not None:
            raise RuntimeError("Camera has connected scene/stereo input; flatten or bake the camera first.")
    # GetInputList keys vary between host versions, use the attributes as IDs.
    inputs = {i.GetAttrs()["INPS_ID"]: i for i in source.GetInputList().values()}
    for key in ("SceneInput", "Stereo.RightCamera"):
        if key in inputs and inputs[key].GetConnectedOutput() is not None:
            raise RuntimeError("Connected scene/stereo input is unsupported. Bake the world-space camera first.")
    comp.StartUndo("Create Camera Time Remap")
    comp.Lock()
    dst = None
    try:
        dst = comp.AddTool("Camera3D", -32768, -32768)
        dst.SetAttrs({"TOOLS_Name": "CameraTimeRemap"})
        controls = {}
        specs = [("CTRSourceTime", "Source Time", 0, -1000, 1000),
                 ("CTRSpeed", "Speed", 1, -4, 4), ("CTROffset", "Offset", 0, -1000, 1000),
                 ("CTRReverse", "Reverse", 0, 0, 1), ("CTRFreeze", "Freeze", 0, 0, 1),
                 ("CTRFreezeFrame", "Freeze Frame", 0, -1000, 1000),
                 ("CTRPivot", "Time Pivot", 0, -1000, 1000),
                 ("CTREffectiveTime", "Effective Source Time", 0, -1000, 1000)]
        for order, (key, label, default, low, high) in enumerate(specs):
            controls[key] = {"LINKS_Name": label, "LINKID_DataType": "Number",
                "INPID_InputControl": "CheckboxControl" if key in ("CTRReverse", "CTRFreeze") else "SliderControl",
                "INP_Default": default, "INP_MinScale": low, "INP_MaxScale": high,
                "ICS_ControlPage": "Time Remap", "IC_ControlID": order}
        dst.UserControls = controls
        dst = dst.Refresh()
        name = dst.Name
        for key, _, default, _, _ in specs:
            dst.SetInput(key, default)
        dst.CTRSourceTime.SetExpression("time")
        formula = ("iif({n}.CTRFreeze > 0.5, {n}.CTRFreezeFrame, "
                   "{n}.CTRPivot + ({n}.CTRSourceTime - {n}.CTRPivot) * {n}.CTRSpeed * "
                   "iif({n}.CTRReverse > 0.5, -1, 1)) + {n}.CTROffset").format(n=name)
        dst.CTREffectiveTime.SetExpression(formula)
        for key in ENUMS:
            if key in inputs:
                value = source.GetInput(key, comp.CurrentTime)
                if value is not None:
                    dst.SetInput(key, value)
        linked = []
        dst_inputs = {i.GetAttrs()["INPS_ID"]: i for i in dst.GetInputList().values()}
        for key in TRANSFORM + CAMERA:
            if key in inputs and key in dst_inputs:
                dst_inputs[key].SetExpression('%s:GetValue("%s", %s.CTREffectiveTime)' % (source.Name, key, name))
                linked.append(key)
        dst.SetData("CameraTimeRemap.Source", source.Name)
        dst.SetData("CameraTimeRemap.Version", "1.0")
        dst.SetInput("Comments", "Camera Time Remap: source=" + source.Name + "; keep source node and name. Link Source Time to Retime numeric frame. Speed is a time multiplier, not integrated velocity.")
        comp.SetActiveTool(dst)
        print("Camera Time Remap created: " + name + "; linked inputs=" + str(len(linked)))
        return dst
    except Exception:
        if dst is not None:
            dst.Delete()
        raise
    finally:
        comp.Unlock()
        comp.EndUndo(True)


if __name__ == "__main__":
    build_camera_time_remap(comp)
