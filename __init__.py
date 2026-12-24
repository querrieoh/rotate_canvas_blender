"""Rotate Canvas: rotate the Image Editor view while painting (Blender extension)."""

import math
import traceback

import bpy
from bpy.app.handlers import persistent
from bpy.props import BoolProperty, FloatProperty, PointerProperty

from . import core, operators, ui


_state = {
    "registered": False,
    "registered_classes": [],
    "property_added": False,
    "draw_handler_installed": False,
    "view_menu_added": False,
    "header_added": False,
    "tools_registered": False,
    "load_handler_added": False,
}


def _redraw(self, context):
    core.tag_redraw_all()


class RotateCanvasProps(bpy.types.PropertyGroup):
    enabled: BoolProperty(
        name="Rotated Canvas",
        description="Show the image rotated and paint through the rotation",
        default=False,
        update=_redraw,
    )
    angle: FloatProperty(
        name="Angle",
        description="Rotation of the canvas view (counter-clockwise)",
        subtype='ANGLE',
        default=0.0,
        soft_min=-math.pi,
        soft_max=math.pi,
        min=-math.tau,
        max=math.tau,
        update=_redraw,
    )
    show_uv_overlay: BoolProperty(
        name="Show UV Overlay",
        description="Draw the active mesh UV wireframe rotated with the canvas",
        default=True,
        update=_redraw,
    )
    debug: BoolProperty(
        name="Debug info",
        description="Show diagnostics in this panel and write a rotate_canvas_log text block for bug reports",
        default=False,
        update=_redraw,
    )
    use_gpu_paint: BoolProperty(
        name="GPU-accelerated paint",
        description="Use the GPU-based paint-through-rotation path (experimental). Falls back to the native Blender paint operator if disabled or on unsupported hardware.",
        default=False,
        update=_redraw,
    )


@persistent
def _on_load(_dummy):
    """Reset transient rotation state when a .blend file is opened."""
    try:
        core.bump_session()
    except Exception as exc:
        core.log("ERROR resetting rotate-canvas session on load: " + traceback.format_exc())

    for wm in tuple(bpy.data.window_managers):
        try:
            props = getattr(wm, "rotate_canvas", None)
            if props is not None:
                props.enabled = False
                props.angle = 0.0
        except Exception as exc:
            core.log(
                "ERROR resetting rotate-canvas properties on load: "
                + traceback.format_exc()
            )


classes = (RotateCanvasProps,) + operators.classes + ui.classes


def _remove_draw_handler():
    if not _state["draw_handler_installed"]:
        return
    try:
        core.remove_draw_handler()
    except Exception:
        core.log("ERROR removing rotate-canvas draw handler: " + traceback.format_exc())
    finally:
        _state["draw_handler_installed"] = False


def _unregister_tools():
    if not _state["tools_registered"]:
        return
    try:
        ui.unregister_tools()
    except Exception:
        core.log("ERROR unregistering rotate-canvas tools: " + traceback.format_exc())
    finally:
        _state["tools_registered"] = False


def register():
    """Register addon components, rolling back if any step fails."""
    if _state["registered"]:
        unregister()

    try:
        for cls in classes:
            bpy.utils.register_class(cls)
            _state["registered_classes"].append(cls)

        bpy.types.WindowManager.rotate_canvas = PointerProperty(type=RotateCanvasProps)
        _state["property_added"] = True

        core.install_draw_handler()
        _state["draw_handler_installed"] = True

        if ui.view_menu_draw not in bpy.types.IMAGE_MT_view._dyn_ui_initialize():
            bpy.types.IMAGE_MT_view.append(ui.view_menu_draw)
            _state["view_menu_added"] = True

        if ui.header_draw not in bpy.types.IMAGE_HT_header._dyn_ui_initialize():
            bpy.types.IMAGE_HT_header.append(ui.header_draw)
            _state["header_added"] = True

        ui.register_tools()
        _state["tools_registered"] = True

        if _on_load not in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.append(_on_load)
            _state["load_handler_added"] = True

        _state["registered"] = True
    except Exception:
        core.log("ERROR registering rotate-canvas addon: " + traceback.format_exc())
        unregister()
        raise


def unregister():
    """Unregister addon components safely, including after partial registration."""
    try:
        core.bump_session()
    except Exception:
        core.log("ERROR stopping rotate-canvas modal session: " + traceback.format_exc())

    if _state["load_handler_added"]:
        try:
            if _on_load in bpy.app.handlers.load_post:
                bpy.app.handlers.load_post.remove(_on_load)
        except Exception:
            core.log("ERROR removing rotate-canvas load handler: " + traceback.format_exc())
        finally:
            _state["load_handler_added"] = False

    _unregister_tools()

    if _state["header_added"]:
        try:
            if ui.header_draw in bpy.types.IMAGE_HT_header:
                bpy.types.IMAGE_HT_header.remove(ui.header_draw)
        except Exception:
            core.log("ERROR removing rotate-canvas header: " + traceback.format_exc())
        finally:
            _state["header_added"] = False

    if _state["view_menu_added"]:
        try:
            if ui.view_menu_draw in bpy.types.IMAGE_MT_view:
                bpy.types.IMAGE_MT_view.remove(ui.view_menu_draw)
        except Exception:
            core.log("ERROR removing rotate-canvas view menu entry: " + traceback.format_exc())
        finally:
            _state["view_menu_added"] = False

    _remove_draw_handler()

    if _state["property_added"]:
        try:
            if hasattr(bpy.types.WindowManager, "rotate_canvas"):
                del bpy.types.WindowManager.rotate_canvas
        except Exception:
            core.log("ERROR removing rotate-canvas property: " + traceback.format_exc())
        finally:
            _state["property_added"] = False

    for cls in reversed(_state["registered_classes"]):
        try:
            if hasattr(bpy.types, cls.__name__):
                bpy.utils.unregister_class(cls)
        except Exception:
            core.log(
                "ERROR unregistering rotate-canvas class " + cls.__name__ + ": "
                + traceback.format_exc()
            )

    _state["registered_classes"].clear()
    _state["registered"] = False
