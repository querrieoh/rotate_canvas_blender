"""Sidebar panel, header button, left-toolbar tool, and View-menu entry."""

import bpy
from bpy.types import WorkSpaceTool

from . import core


def _draw_controls(layout, context):
    p = core.props(context)
    layout.operator("image.rotate_canvas_toggle", text="Rotated Canvas", depress=p.enabled)

    controls = layout.row(align=True)
    controls.enabled = p.enabled
    controls.prop(p, "angle", text="Angle")
    controls.operator("image.rotate_canvas_reset", text="", icon='LOOP_BACK')
    layout.prop(p, "show_uv_overlay", text="Show UV Overlay")


class IMAGE_PT_rotate_canvas(bpy.types.Panel):
    bl_label = "Rotate Canvas"
    bl_idname = "IMAGE_PT_rotate_canvas"
    bl_space_type = 'IMAGE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Rotate"

    def draw(self, context):
        layout = self.layout
        p = core.props(context)
        space = context.space_data

        _draw_controls(layout, context)

        if p.enabled and space is not None:
            if space.ui_mode not in core.VIEW_MODES:
                layout.label(text="Use View or Paint mode", icon='INFO')
            elif space.ui_mode == 'PAINT' and not core.tool_supported(context):
                layout.label(text="Tool not supported: view unrotated", icon='INFO')

        if core.last_error():
            err = layout.box()
            err.alert = True
            err.label(text="Last error:", icon='ERROR')
            err.label(text=core.last_error())


class IMAGE_WT_rotate_canvas(WorkSpaceTool):
    bl_space_type = 'IMAGE_EDITOR'
    bl_context_mode = 'PAINT'
    bl_idname = "rotate_canvas.rotate_view"
    bl_label = "Rotate Canvas"
    bl_description = "Rotate the Image Editor canvas view like in a drawing program"
    bl_icon = "ops.transform.rotate"
    bl_widget = None
    bl_keymap = (
        ("image.rotate_canvas_drag", {"type": 'LEFTMOUSE', "value": 'PRESS'}, None),
    )

    def draw_settings(context, layout, tool):
        _draw_controls(layout, context)


def header_draw(self, context):
    space = context.space_data
    if space is None or space.type != 'IMAGE_EDITOR':
        return
    p = core.props(context)
    row = self.layout.row(align=True)
    row.enabled = space.image is not None and space.ui_mode in core.VIEW_MODES
    row.operator(
        "image.rotate_canvas_toggle",
        text="",
        icon='DRIVER_ROTATIONAL_DIFFERENCE',
        depress=p.enabled,
    )
    if p.enabled:
        row.prop(p, "angle", text="")
        row.operator("image.rotate_canvas_reset", text="", icon='LOOP_BACK')


def view_menu_draw(self, context):
    self.layout.separator()
    self.layout.operator("image.rotate_canvas_toggle", text="Rotated Canvas")


def register_tools():
    bpy.utils.register_tool(IMAGE_WT_rotate_canvas, separator=True, group=False)


def unregister_tools():
    try:
        bpy.utils.unregister_tool(IMAGE_WT_rotate_canvas)
    except Exception:
        pass


classes = (IMAGE_PT_rotate_canvas,)
