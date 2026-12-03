# Run with the generated CameraTimeRemap camera selected.
import re

def link_retime(comp):
    dst = comp.ActiveTool
    if dst is None or dst.GetData("CameraTimeRemap.Version") is None:
        raise RuntimeError("Select a camera created by CameraTimeRemap first.")
    answer = comp.AskUser("Link Source Time to Retime", {
        1: {1: "Node", "Name": "Retime node name (same level)", 2: "Text", "Default": "Retime1"},
        2: {1: "InputID", "Name": "Numeric frame input ID", 2: "Text", "Default": "SourceTime"}
    })
    if answer is None:
        return
    node_name, input_id = answer["Node"], answer["InputID"]
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", node_name):
        raise RuntimeError("Use a node name containing letters, digits and underscores.")
    src = comp.FindTool(node_name)
    if src is None or src.Name == dst.Name:
        raise RuntimeError("Retime node not found, or self-reference selected.")
    inputs = {i.GetAttrs()["INPS_ID"]: i for i in src.GetInputList().values()}
    if input_id not in inputs or inputs[input_id].GetAttrs().get("INPS_DataType") != "Number":
        raise RuntimeError("Choose an existing Number input representing the source FRAME, not speed or timecode.")
    # Use GetValue at current time so IDs containing dots also work.
    safe_id = input_id.replace("\\", "\\\\").replace('"', '\\"')
    expression = '%s:GetValue("%s", time)' % (src.Name, safe_id)
    comp.StartUndo("Link Camera Time Remap to Retime")
    try:
        dst.CTRSourceTime.SetExpression(expression)
        print("Source Time linked: " + expression)
    finally:
        comp.EndUndo(True)

if __name__ == "__main__":
    link_retime(comp)

