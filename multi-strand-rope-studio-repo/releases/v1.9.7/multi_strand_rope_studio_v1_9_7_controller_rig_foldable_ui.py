bl_info = {
    "name": "Multi-Strand Rope Studio (多股缠绕绳索工作台)",
    "author": "AI Assistant",
    "version": (1, 9, 7),
    "blender": (5, 0, 0),
    "location": "View3D > Sidebar (N) > 绳索工具",
    "description": "Professional multi-strand rope modeling, curve and bone rigging, animation presets and baking",
    "category": "Add Mesh",
}

import math
import time
import bpy
from bpy.app.handlers import persistent
from bpy.props import (
    BoolProperty,
    CollectionProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)
from mathutils import Euler, Matrix, Vector

PANEL_CATEGORY = "绳索工具"
PROP_GROUP_NAME = "rope_studio_5x_props"
_UPDATING_FLAG = False
_CURVE_REFRESH_PENDING = set()
_CURVE_REFRESH_TIMER_ACTIVE = False
_CURVE_REFRESH_LAST_CHANGE = 0.0
_CURVE_REFRESH_QUIET_PERIOD = 0.45
_CURVE_REFRESH_TIMER_INTERVAL = 0.12

UI_TEXT = {
    "ZH": {
        "panel_main": "多股缠绕绳索工作台",
        "panel_models": "绳索模型列表（独立参数切换）",
        "panel_global": "一、整体绳子参数",
        "panel_strand": "二、独立多股参数（可逐股折叠）",
        "panel_matrix": "三、矩阵复制排列与单独调整",
        "panel_bake": "四、动画烘焙",
        "lang_btn": "中英切换: 中文 (EN)",
        "realtime_preview": "实时预览与帧动画联动",
        "base_name": "绳索前缀",
        "target_curve": "目标曲线",
        "align_closed_loop": "闭环头尾相位对齐",
        "cap_ends": "端口封口",
        "fit_curve_len": "匹配曲线全长",
        "refresh_strands": "生成 / 刷新绳股",
        "new_model_instance": "新建独立绳索模型",
        "del_model_instance": "删除当前模型",
        "bake_anim": "烘焙动画",
        "rope_length": "绳子总长",
        "helix_radius": "基础缠绕半径",
        "strand_radius": "基础单股粗细",
        "twists_per_meter": "每米基础圈数",
        "grow_progress": "生长进度",
        "anim_twist_factor": "缠绕倍率",
        "anim_spin_deg": "旋转角度",
        "path_samples": "路径采样段数",
        "ring_segments": "单股圆周分段",
        "add_subsurf": "表面细分",
        "subsurf_levels": "细分级别",
        "strand_count": "绳子股数",
        "strand_item_fmt": "第 {idx:02d} 股（{prefix}_Strand_{idx:02d}）",
        "length_scale": "长度倍率",
        "radius_scale": "粗细倍率",
        "helix_scale": "缠绕半径倍率",
        "phase_offset_deg": "相位偏移",
        "matrix_enable": "启用虚拟矩阵排列（共享网格省内存）",
        "matrix_count_x": "X 数量",
        "matrix_count_y": "Y 数量",
        "matrix_count_z": "Z 数量",
        "matrix_step": "步进间距 (X, Y, Z)",
        "matrix_center": "居中对齐矩阵",
        "matrix_rot_step_deg": "逐项旋转步进 (度)",
        "matrix_scale_step": "逐项缩放步进",
        "matrix_twist_step": "逐项缠绕倍率步进",
        "matrix_phase_step_deg": "逐项相位步进 (度)",
        "matrix_grow_step": "逐项生长进度步进",
        "matrix_generate": "生成 / 更新矩阵副本",
        "matrix_clear": "清除矩阵副本",
        "matrix_list_title": "矩阵副本列表（点选单独调整）",
        "matrix_item_active": "启用此副本",
        "matrix_item_pos": "单独位置偏移",
        "matrix_item_rot": "单独旋转 (度)",
        "matrix_item_scale": "单独缩放",
        "matrix_item_twist": "单独缠绕倍率偏移",
        "matrix_item_phase": "单独相位偏移 (度)",
        "matrix_item_grow": "单独生长进度偏移",
        "matrix_item_reset": "重置该项单独调整",
        "matrix_item_remove": "移除该项",
        "props_missing": "属性未初始化",
        "err_no_props": "未找到属性组",
        "err_curve_verts": "曲线顶点数不足，无法采样。",
        "err_curve_short": "曲线总长度过短。",
        "warn_curve_short": "目标曲线长度过短",
        "warn_last_model": "至少保留一个绳索配置项",
        "err_frame_range": "时间轴结束帧必须大于起始帧",
        "info_key": "第 {frame} 帧已记录 [{path}] 关键帧",
        "weave_anim_btn": "一键生成编织生长动画",
        "weave_start_frame": "起始帧",
        "weave_end_frame": "结束帧",
        "weave_total_spin": "总旋转角度(度)",
        "weave_stagger": "逐股错落强度",
        "weave_auto_bake": "生成后自动烘焙形态键",
        "info_weave_done": "已生成 {start}~{end} 帧编织生长动画",
        "info_fit": "已将绳子总长设为曲线全长: {val:.4f} m",
        "info_refresh": "已生成/刷新 {count} 个独立绳股",
        "info_new_model": "已新建独立绳索配置 [{name}]，可直接拾取曲线或点击生成",
        "info_del_model": "已移除绳索配置 [{name}]",
        "info_matrix_gen": "已生成/更新 {count} 个矩阵副本",
        "info_matrix_clr": "已清除 [{name}] 的矩阵副本",
        "info_matrix_reset": "已重置矩阵项 #{idx} 的单独调整",
        "info_bake": "已完成 {start}~{end} 帧动画烘焙",
        "panel_material": "四、材质与色彩设置",
        "panel_bake_v17": "五、动画烘焙",
        "mat_slot_picker": "指定已有材质",
        "mat_preset": "材质预设风格",
        "mat_base_color": "基础颜色",
        "mat_roughness": "粗糙度",
        "mat_metallic": "金属度",
        "mat_emission_strength": "自发光强度",
        "mat_per_strand_tint": "逐股色相微调（彩虹/多股区分）",
        "mat_apply_btn": "一键应用材质",
        "mat_popup_btn": "材质设置弹窗",
        "mat_clear_btn": "清除材质",
        "info_mat_applied": "已为 [{name}] 的 {count} 个对象应用材质",
        "info_mat_cleared": "已清除 [{name}] 的材质槽",
    },
    "EN": {
        "panel_main": "Multi-Strand Rope Studio",
        "panel_models": "Rope Models (Independent Params)",
        "panel_global": "1. Global Rope Parameters",
        "panel_strand": "2. Per-Strand Parameters (Collapsible)",
        "panel_matrix": "3. Matrix Array & Per-Item Edit",
        "panel_bake": "4. Bake Animation",
        "lang_btn": "Language: EN (中文)",
        "realtime_preview": "Realtime Preview & Timeline Sync",
        "base_name": "Rope Prefix",
        "target_curve": "Target Curve",
        "align_closed_loop": "Align Closed-Loop Phase",
        "cap_ends": "Cap Rope Ends",
        "fit_curve_len": "Fit Curve Length",
        "refresh_strands": "Build / Refresh Strands",
        "new_model_instance": "New Rope Model",
        "del_model_instance": "Delete Model",
        "bake_anim": "Bake Animation",
        "rope_length": "Rope Length",
        "helix_radius": "Base Helix Radius",
        "strand_radius": "Base Strand Radius",
        "twists_per_meter": "Base Turns / Meter",
        "grow_progress": "Grow Progress",
        "anim_twist_factor": "Twist Multiplier",
        "anim_spin_deg": "Spin Angle",
        "path_samples": "Path Samples",
        "ring_segments": "Ring Segments",
        "add_subsurf": "Subdivision Surface",
        "subsurf_levels": "Subsurf Levels",
        "strand_count": "Strand Count",
        "strand_item_fmt": "Strand {idx:02d} ({prefix}_Strand_{idx:02d})",
        "length_scale": "Length Scale",
        "radius_scale": "Radius Scale",
        "helix_scale": "Helix Scale",
        "phase_offset_deg": "Phase Offset",
        "matrix_enable": "Enable Matrix Array",
        "matrix_count_x": "Count X",
        "matrix_count_y": "Count Y",
        "matrix_count_z": "Count Z",
        "matrix_step": "Step Spacing (X, Y, Z)",
        "matrix_center": "Center Matrix Grid",
        "matrix_rot_step_deg": "Rot Step (deg)",
        "matrix_scale_step": "Scale Step",
        "matrix_twist_step": "Twist Step",
        "matrix_phase_step_deg": "Phase Step (deg)",
        "matrix_grow_step": "Grow Step",
        "matrix_generate": "Build / Update Matrix Copies",
        "matrix_clear": "Clear Matrix Copies",
        "matrix_list_title": "Matrix Copies (Select to Edit Individually)",
        "matrix_item_active": "Enable Copy",
        "matrix_item_pos": "Custom Pos Offset",
        "matrix_item_rot": "Custom Rot (deg)",
        "matrix_item_scale": "Custom Scale",
        "matrix_item_twist": "Custom Twist Offset",
        "matrix_item_phase": "Custom Phase Offset (deg)",
        "matrix_item_grow": "Custom Grow Offset",
        "matrix_item_reset": "Reset Custom Offset",
        "matrix_item_remove": "Remove Copy",
        "props_missing": "Properties not initialized",
        "err_no_props": "Property group not found",
        "err_curve_verts": "Not enough curve vertices to sample.",
        "err_curve_short": "Curve total length is too short.",
        "warn_curve_short": "Target curve length is too short",
        "warn_last_model": "At least one rope model entry must remain",
        "err_frame_range": "Timeline end frame must be greater than start frame",
        "info_key": "Keyframe inserted at frame {frame} for [{path}]",
        "weave_anim_btn": "Auto Weaving Growth Anim",
        "weave_start_frame": "Start Frame",
        "weave_end_frame": "End Frame",
        "weave_total_spin": "Total Spin (deg)",
        "weave_stagger": "Strand Stagger",
        "weave_auto_bake": "Auto Bake Shape Keys",
        "info_weave_done": "Generated weaving growth anim ({start}~{end})",
        "info_fit": "Rope length set to full curve length: {val:.4f} m",
        "info_refresh": "Built/refreshed {count} independent strand objects",
        "info_new_model": "Created new rope model [{name}], pick a curve or click Build",
        "info_del_model": "Removed rope model [{name}]",
        "info_matrix_gen": "Built/updated {count} matrix copies",
        "info_matrix_clr": "Cleared matrix copies for [{name}]",
        "info_matrix_reset": "Reset custom overrides for matrix item #{idx}",
        "info_bake": "Baked animation across frames {start}~{end}",
        "panel_material": "4. Material & Color Setup",
        "panel_bake_v17": "5. Bake Animation",
        "mat_slot_picker": "Existing Material",
        "mat_preset": "Material Preset",
        "mat_base_color": "Base Color",
        "mat_roughness": "Roughness",
        "mat_metallic": "Metallic",
        "mat_emission_strength": "Emission Strength",
        "mat_per_strand_tint": "Per-Strand Hue Variation",
        "mat_apply_btn": "One-Click Apply Material",
        "mat_popup_btn": "Material Popup Window",
        "mat_clear_btn": "Clear Materials",
        "info_mat_applied": "Applied material to {count} objects for [{name}]",
        "info_mat_cleared": "Cleared material slots for [{name}]",
    },
}


def iter_action_fcurves(action):
    """兼容 Blender 4.x(action.fcurves) 与 5.0+(分层 Action: layers/strips/channelbags)"""
    if action is None:
        return
    legacy = getattr(action, "fcurves", None)
    if legacy is not None:
        for fc in legacy:
            yield fc
        return
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for cbag in getattr(strip, "channelbags", []):
                for fc in cbag.fcurves:
                    yield fc


def remove_action_fcurves(action, predicate):
    """删除满足 predicate(fc) 的 F 曲线，兼容新旧 Action API"""
    if action is None:
        return
    legacy = getattr(action, "fcurves", None)
    if legacy is not None:
        for fc in [f for f in legacy if predicate(f)]:
            legacy.remove(fc)
        return
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for cbag in getattr(strip, "channelbags", []):
                for fc in [f for f in cbag.fcurves if predicate(f)]:
                    cbag.fcurves.remove(fc)


def _model_fcurve_prefix(model, root_props) -> str:
    """当前模型在场景属性中的 F 曲线路径前缀，例如 rope_studio_5x_props.models[0]."""
    idx = 0
    for i, m in enumerate(root_props.models):
        if m.as_pointer() == model.as_pointer():
            idx = i
            break
    return f"{PROP_GROUP_NAME}.models[{idx}]."


def get_lang(root_props=None) -> str:
    if root_props is not None and getattr(root_props, "ui_lang", "ZH") in UI_TEXT:
        return root_props.ui_lang
    scene = getattr(bpy.context, "scene", None)
    scene_props = getattr(scene, PROP_GROUP_NAME, None) if scene else None
    if scene_props is not None and getattr(scene_props, "ui_lang", "ZH") in UI_TEXT:
        return scene_props.ui_lang
    return "ZH"


def tr(key: str, root_props=None, **kwargs) -> str:
    lang = get_lang(root_props)
    text = UI_TEXT.get(lang, UI_TEXT["ZH"]).get(key, UI_TEXT["ZH"].get(key, key))
    if kwargs:
        return text.format(**kwargs)
    return text


def curve_poll_callback(self, obj):
    return obj is not None and obj.type == "CURVE"


def ensure_default_model_exists(root_props):
    if len(root_props.models) == 0:
        m = root_props.models.add()
        m.base_name = "Rope"
        root_props.active_model_index = 0
    if root_props.active_model_index < 0 or root_props.active_model_index >= len(root_props.models):
        root_props.active_model_index = max(0, len(root_props.models) - 1)


def get_active_model(root_props):
    if root_props is None or len(root_props.models) == 0:
        return None
    idx = max(0, min(root_props.active_model_index, len(root_props.models) - 1))
    return root_props.models[idx]


def sync_per_strand_items(model):
    while len(model.per_strand_items) < model.strand_count:
        model.per_strand_items.add()
    while len(model.per_strand_items) > model.strand_count:
        model.per_strand_items.remove(len(model.per_strand_items) - 1)


def has_existing_strands(model) -> bool:
    prefix = f"{model.base_name}_Strand_"
    return any(obj.name.startswith(prefix) for obj in bpy.data.objects)


def has_existing_matrix_copies(model) -> bool:
    prefix = f"{model.base_name}_Mat_"
    return any(obj.name.startswith(prefix) for obj in bpy.data.objects)


def model_has_baked_strands(model) -> bool:
    """主绳股是否带有已烘焙的形态键动画（此时帧切换不能重建网格，否则形态键会丢失）"""
    prefix = f"{model.base_name}_Strand_"
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.name.startswith(prefix) and obj.get("rope5_baked"):
            if obj.data is not None and obj.data.shape_keys is not None:
                return True
    return False


def safe_rebuild_model(model, root_props, force: bool = False, update_matrix: bool = True):
    global _UPDATING_FLAG
    if _UPDATING_FLAG or model is None or root_props is None:
        return
    if not force and not root_props.realtime_preview:
        return
    _UPDATING_FLAG = True
    try:
        rebuild_model_strands(model, root_props)
        if update_matrix and (model.matrix_enabled or has_existing_matrix_copies(model)):
            apply_matrix_transforms_fast(model)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


def on_model_target_curve_update(self, context):
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    _UPDATING_FLAG = True
    try:
        if self.target_curve is not None and self.target_curve.type == "CURVE":
            total_len = get_curve_total_length(self.target_curve)
            if total_len > 1e-5:
                self.rope_length = min(1000.0, total_len)
            rebuild_model_strands(self, root_props)
            if self.matrix_enabled or has_existing_matrix_copies(self):
                rebuild_matrix_copies(self, root_props)
        elif root_props.realtime_preview and (has_existing_strands(self) or has_existing_matrix_copies(self)):
            rebuild_model_strands(self, root_props)
            if self.matrix_enabled or has_existing_matrix_copies(self):
                rebuild_matrix_copies(self, root_props)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


def on_model_param_update(self, context):
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    model = self if isinstance(self, RopeModelSettings) else get_active_model(root_props)
    if model is None:
        return
    if model.target_curve is not None or has_existing_strands(model) or has_existing_matrix_copies(model):
        _UPDATING_FLAG = True
        try:
            rebuild_model_strands(model, root_props)
            if model.matrix_enabled or has_existing_matrix_copies(model):
                rebuild_matrix_copies(model, root_props)
        except Exception as exc:
            print(f"[RopeStudio] {exc}")
        finally:
            _UPDATING_FLAG = False


def on_matrix_grid_param_update(self, context):
    """矩阵网格数量、间距、步进等变化时，重建矩阵槽位列表并刷新副本"""
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    model = self if isinstance(self, RopeModelSettings) else get_active_model(root_props)
    if model is None:
        return
    _UPDATING_FLAG = True
    try:
        if not has_existing_strands(model) and model.target_curve is not None:
            rebuild_model_strands(model, root_props)
        if model.matrix_enabled:
            sync_matrix_items_from_grid(model)
            if root_props.realtime_preview:
                rebuild_matrix_copies(model, root_props)
        elif root_props.realtime_preview and has_existing_matrix_copies(model):
            clear_matrix_objects(model)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


def on_matrix_transform_only_update(self, context):
    """位置/旋转/缩放/开关变化时，仅更新虚拟矩阵物体变换，零网格重建"""
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    model = get_active_model(root_props)
    if model is None or not root_props.realtime_preview:
        return
    _UPDATING_FLAG = True
    try:
        if model.matrix_enabled or has_existing_matrix_copies(model):
            apply_matrix_transforms_fast(model)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


def on_matrix_item_mesh_update(self, context):
    """单个矩阵副本修改扭转/相位/生长偏移时，仅更新该项网格"""
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    model = get_active_model(root_props)
    if model is None or not root_props.realtime_preview:
        return
    _UPDATING_FLAG = True
    try:
        if not has_existing_strands(model) and model.target_curve is not None:
            rebuild_model_strands(model, root_props)
        if model.matrix_enabled or has_existing_matrix_copies(model):
            rebuild_matrix_copies(model, root_props)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


def on_model_strand_count_update(self, context):
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    _UPDATING_FLAG = True
    try:
        sync_per_strand_items(self)
        if root_props.realtime_preview and (self.target_curve is not None or has_existing_strands(self)):
            rebuild_model_strands(self, root_props)
            if self.matrix_enabled or has_existing_matrix_copies(self):
                rebuild_matrix_copies(self, root_props)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


def on_model_base_name_update(self, context):
    global _UPDATING_FLAG
    if _UPDATING_FLAG:
        return
    root_props = getattr(context.scene, PROP_GROUP_NAME, None)
    if root_props is None:
        return
    new_prefix = self.base_name.strip()
    if not new_prefix:
        return
    old_prefix = self.last_synced_prefix
    _UPDATING_FLAG = True
    try:
        if old_prefix and old_prefix != new_prefix:
            old_strand_prefix = f"{old_prefix}_Strand_"
            old_mat_prefix = f"{old_prefix}_Mat_"
            for obj in list(bpy.data.objects):
                if obj.name.startswith(old_strand_prefix):
                    suffix = obj.name[len(old_strand_prefix):]
                    obj.name = f"{new_prefix}_Strand_{suffix}"
                    if obj.data:
                        obj.data.name = f"{obj.name}_Mesh"
                elif obj.name.startswith(old_mat_prefix):
                    suffix = obj.name[len(old_mat_prefix):]
                    obj.name = f"{new_prefix}_Mat_{suffix}"
                    if obj.data:
                        obj.data.name = f"{obj.name}_Mesh"
            old_col = bpy.data.collections.get(f"{old_prefix}_Strands")
            if old_col is not None and f"{new_prefix}_Strands" not in bpy.data.collections:
                old_col.name = f"{new_prefix}_Strands"
            old_mcol = bpy.data.collections.get(f"{old_prefix}_Matrix")
            if old_mcol is not None and f"{new_prefix}_Matrix" not in bpy.data.collections:
                old_mcol.name = f"{new_prefix}_Matrix"
            old_path = bpy.data.objects.get(f"{old_prefix}_Path")
            if (
                old_path is not None
                and old_path is not self.target_curve
                and f"{new_prefix}_Path" not in bpy.data.objects
            ):
                old_path.name = f"{new_prefix}_Path"
                if old_path.data is not None:
                    old_path.data.name = f"{new_prefix}_PathData"
        self.last_synced_prefix = new_prefix
        if root_props.realtime_preview and (self.target_curve is not None or has_existing_strands(self)):
            rebuild_model_strands(self, root_props)
            if self.matrix_enabled or has_existing_matrix_copies(self):
                rebuild_matrix_copies(self, root_props)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False



def ensure_render_visibility_and_setup(model, scene=None, create_camera=False):
    """确保主绳股、矩阵副本及所在集合在渲染中可见；若场景无相机/世界光则自动兜底"""
    if scene is None:
        scene = bpy.context.scene

    prefixes = (f"{model.base_name}_Strand_", f"{model.base_name}_Mat_")
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.name.startswith(prefixes):
            obj.hide_render = False
            obj.hide_viewport = False
            if obj.data and len(obj.data.vertices) == 0:
                pass

    for cname in (f"{model.base_name}_Strands", f"{model.base_name}_Matrix"):
        col = bpy.data.collections.get(cname)
        if col is not None:
            col.hide_render = False
            col.hide_viewport = False

    # 若场景没有活动相机，自动创建并对齐到绳索/矩阵中心
    if not create_camera:
        return

    if scene.camera is None:
        existing_cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
        if existing_cams:
            scene.camera = existing_cams[0]
        else:
            cam_data = bpy.data.cameras.new(f"{model.base_name}_RenderCam")
            cam_obj = bpy.data.objects.new(f"{model.base_name}_RenderCam", cam_data)
            scene.collection.objects.link(cam_obj)
            scene.camera = cam_obj

            target_objs = [
                o for o in bpy.data.objects
                if o.type == "MESH" and (o.name.startswith(f"{model.base_name}_Strand_") or o.name.startswith(f"{model.base_name}_Mat_"))
            ]
            if target_objs:
                center = Vector((0.0, 0.0, 0.0))
                cnt = 0
                for o in target_objs:
                    if o.data and len(o.data.vertices) > 0:
                        center += o.matrix_world @ o.data.vertices[0].co
                        cnt += 1
                if cnt > 0:
                    center /= cnt
                cam_obj.location = center + Vector((2.2, -2.4, 1.8))
                direction = center - cam_obj.location
                if direction.length > 1e-5:
                    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
            else:
                cam_obj.location = (2.5, -2.5, 2.0)
                cam_obj.rotation_euler = Euler((math.radians(60.0), 0.0, math.radians(45.0)), "XYZ")

    # 若世界环境完全无背景节点，确保有基础环境光避免全黑
    if scene.world is None:
        w = bpy.data.worlds.new(f"{model.base_name}_World")
        scene.world = w
    if scene.world and scene.world.use_nodes:
        nt = scene.world.node_tree
        bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
        if bg is not None and bg.inputs["Strength"].default_value <= 0.0:
            bg.inputs["Strength"].default_value = 0.6


@persistent
def on_render_pre(scene, depsgraph):
    """渲染开始前自动刷新网格、矩阵与渲染可见性"""
    global _UPDATING_FLAG
    root_props = getattr(scene, PROP_GROUP_NAME, None)
    if root_props is None or _UPDATING_FLAG:
        return
    _UPDATING_FLAG = True
    try:
        for model in root_props.models:
            if model.target_curve is not None or has_existing_strands(model) or model.matrix_enabled or has_existing_matrix_copies(model):
                if not has_existing_strands(model):
                    rebuild_model_strands(model, root_props)
                if model.matrix_enabled or has_existing_matrix_copies(model):
                    rebuild_matrix_copies(model, root_props)
                if scene.animation_data and scene.animation_data.action:
                    mat_paths = {"material_color", "material_roughness", "material_metallic", "material_emission_strength", "material_per_strand_tint"}
                    if any(any(p in (fc.data_path or "") for p in mat_paths) for fc in iter_action_fcurves(scene.animation_data.action)):
                        apply_material_to_model(model)
                ensure_render_visibility_and_setup(model, scene, create_camera=True)
    except Exception as exc:
        print(f"[RopeStudio RenderPre] {exc}")
    finally:
        _UPDATING_FLAG = False


@persistent
def on_frame_change_post(scene, depsgraph):
    global _UPDATING_FLAG
    root_props = getattr(scene, PROP_GROUP_NAME, None)
    if root_props is None or not root_props.realtime_preview or _UPDATING_FLAG:
        return
    _UPDATING_FLAG = True
    try:
        for model in root_props.models:
            if model.target_curve is not None or has_existing_strands(model):
                if not model_has_baked_strands(model):
                    rebuild_model_strands(model, root_props)
                if model.matrix_enabled or has_existing_matrix_copies(model):
                    rebuild_matrix_copies(model, root_props)
    except Exception as exc:
        print(f"[RopeStudio] {exc}")
    finally:
        _UPDATING_FLAG = False


class PerStrandItem(bpy.types.PropertyGroup):
    expanded: BoolProperty(name="Expand", default=False)
    length_scale: FloatProperty(name="Length Scale", default=1.0, min=0.05, max=5.0, update=on_model_param_update)
    radius_scale: FloatProperty(name="Radius Scale", default=1.0, min=0.05, max=5.0, update=on_model_param_update)
    helix_scale: FloatProperty(name="Helix Scale", default=1.0, min=0.0, max=5.0, update=on_model_param_update)
    phase_offset_deg: FloatProperty(name="Phase Offset", default=0.0, min=-360.0, max=360.0, update=on_model_param_update)


class MatrixCopyItem(bpy.types.PropertyGroup):
    """单个矩阵副本条目，支持单独开关与单独微调"""

    enabled: BoolProperty(name="Enable Copy", default=True, update=on_matrix_transform_only_update)
    slot_key: StringProperty(name="Slot Key", default="")
    grid_x: IntProperty(name="Grid X", default=0)
    grid_y: IntProperty(name="Grid Y", default=0)
    grid_z: IntProperty(name="Grid Z", default=0)
    seq_index: IntProperty(name="Seq Index", default=0)

    custom_pos: FloatVectorProperty(
        name="Custom Pos Offset",
        size=3,
        default=(0.0, 0.0, 0.0),
        unit="LENGTH",
        update=on_matrix_transform_only_update,
    )
    custom_rot_deg: FloatVectorProperty(
        name="Custom Rot (deg)",
        size=3,
        default=(0.0, 0.0, 0.0),
        update=on_matrix_transform_only_update,
    )
    custom_scale: FloatVectorProperty(
        name="Custom Scale",
        size=3,
        default=(1.0, 1.0, 1.0),
        min=0.01,
        max=20.0,
        update=on_matrix_transform_only_update,
    )
    custom_twist_offset: FloatProperty(
        name="Custom Twist Offset",
        default=0.0,
        min=-20.0,
        max=20.0,
        update=on_matrix_item_mesh_update,
    )
    custom_phase_offset_deg: FloatProperty(
        name="Custom Phase Offset (deg)",
        default=0.0,
        min=-720.0,
        max=720.0,
        update=on_matrix_item_mesh_update,
    )
    custom_grow_offset: FloatProperty(
        name="Custom Grow Offset",
        default=0.0,
        min=-1.0,
        max=1.0,
        update=on_matrix_item_mesh_update,
    )


class RopeModelSettings(bpy.types.PropertyGroup):
    base_name: StringProperty(name="Rope Prefix", default="Rope", update=on_model_base_name_update)
    last_synced_prefix: StringProperty(name="Last Synced Prefix", default="Rope")
    target_curve: PointerProperty(
        name="Target Curve",
        type=bpy.types.Object,
        poll=curve_poll_callback,
        update=on_model_target_curve_update,
    )
    # v1.9.0：独立控制曲线。绑定后优先使用 rig_curve 作为绳索路径。
    rig_enabled: BoolProperty(name="Curve Rig Enabled", default=False)
    rig_curve: PointerProperty(name="Rig Control Curve", type=bpy.types.Object, poll=curve_poll_callback)
    rig_source_curve: PointerProperty(name="Original Source Curve", type=bpy.types.Object, poll=curve_poll_callback)
    rig_lock_topology: BoolProperty(name="Lock Topology While Bound", default=True)
    bone_rig_enabled: BoolProperty(name="Bone Rig Enabled", default=False)
    bone_rig_object: PointerProperty(name="Bone Rig Armature", type=bpy.types.Object)
    bone_count: IntProperty(name="Bone Count", default=12, min=2, max=128)
    controller_count: IntProperty(name="控制器数量", description="沿骨骼链生成的控制骨骼数量，至少包含头尾控制器", default=5, min=2, max=16)
    bone_weight_smoothing: FloatProperty(
        name="权重平滑", description="控制相邻骨骼之间的权重过渡；数值越高，过渡越柔和",
        default=0.65, min=0.0, max=1.0, subtype="FACTOR"
    )
    align_closed_loop: BoolProperty(name="Align Closed-Loop Phase", default=True, update=on_model_param_update)
    cap_ends: BoolProperty(name="Cap Rope Ends", default=True, update=on_model_param_update)

    rope_length: FloatProperty(
        name="Rope Length", default=6.2832, min=0.05, max=1000.0, soft_max=20.0, unit="LENGTH", update=on_model_param_update
    )
    helix_radius: FloatProperty(
        name="Base Helix Radius", default=0.06, min=0.001, max=10.0, unit="LENGTH", update=on_model_param_update
    )
    strand_radius: FloatProperty(
        name="Base Strand Radius", default=0.032, min=0.001, max=10.0, unit="LENGTH", update=on_model_param_update
    )
    twists_per_meter: FloatProperty(
        name="Base Turns / Meter", default=4.0, min=-100.0, max=100.0, update=on_model_param_update
    )
    grow_progress: FloatProperty(
        name="Grow Progress", default=1.0, min=0.01, max=1.0, update=on_model_param_update
    )
    anim_twist_factor: FloatProperty(
        name="Twist Multiplier", default=1.0, min=-20.0, max=20.0, update=on_model_param_update
    )
    anim_spin_deg: FloatProperty(
        name="Spin Angle", default=0.0, min=-7200.0, max=7200.0, update=on_model_param_update
    )
    path_samples: IntProperty(
        name="Path Samples", default=180, min=24, max=2000, update=on_model_param_update
    )
    ring_segments: IntProperty(
        name="Ring Segments", default=12, min=6, max=64, update=on_model_param_update
    )
    add_subsurf: BoolProperty(name="Subdivision Surface", default=True, update=on_model_param_update)
    subsurf_levels: IntProperty(
        name="Subsurf Levels", default=1, min=0, max=4, update=on_model_param_update
    )

    strand_count: IntProperty(
        name="Strand Count", default=3, min=1, max=12, update=on_model_strand_count_update
    )
    per_strand_items: CollectionProperty(type=PerStrandItem)

    # 矩阵复制排列参数
    matrix_enabled: BoolProperty(name="Enable Matrix Array", default=False, update=on_matrix_grid_param_update)
    matrix_count_x: IntProperty(name="Count X", default=3, min=1, max=25, update=on_matrix_grid_param_update)
    matrix_count_y: IntProperty(name="Count Y", default=2, min=1, max=25, update=on_matrix_grid_param_update)
    matrix_count_z: IntProperty(name="Count Z", default=1, min=1, max=25, update=on_matrix_grid_param_update)
    matrix_step: FloatVectorProperty(
        name="Step Spacing",
        size=3,
        default=(0.45, 0.45, 0.45),
        unit="LENGTH",
        update=on_matrix_grid_param_update,
    )
    matrix_center: BoolProperty(name="Center Matrix Grid", default=False, update=on_matrix_grid_param_update)
    matrix_rot_step_deg: FloatVectorProperty(
        name="Rot Step (deg)",
        size=3,
        default=(0.0, 0.0, 0.0),
        update=on_matrix_grid_param_update,
    )
    matrix_scale_step: FloatVectorProperty(
        name="Scale Step",
        size=3,
        default=(0.0, 0.0, 0.0),
        min=-0.95,
        max=5.0,
        update=on_matrix_grid_param_update,
    )
    matrix_twist_step: FloatProperty(
        name="Twist Step", default=0.0, min=-10.0, max=10.0, update=on_matrix_grid_param_update
    )
    matrix_phase_step_deg: FloatProperty(
        name="Phase Step (deg)", default=0.0, min=-360.0, max=360.0, update=on_matrix_grid_param_update
    )
    matrix_grow_step: FloatProperty(
        name="Grow Step", default=0.0, min=-0.5, max=0.5, update=on_matrix_grid_param_update
    )

    matrix_items: CollectionProperty(type=MatrixCopyItem)
    active_matrix_index: IntProperty(name="Active Matrix Item", default=0)

    # 材质设置属性
    assigned_material: PointerProperty(
        name="Existing Material",
        type=bpy.types.Material,
    )
    material_preset: EnumProperty(
        name="Material Preset",
        items=[
            ("HEMP_ROPE", "天然麻绳 / 织物 (Hemp/Fabric)", "暖棕编织粗糙质感"),
            ("GOLD_WIRE", "金属金丝 / 铜缆 (Gold/Copper)", "高光泽金属拉丝质感"),
            ("STEEL_CABLE", "不锈钢钢缆 (Steel Cable)", "冷灰高金属度钢丝绳"),
            ("SILK_SATIN", "丝绸缎带 / 尼龙 (Silk/Nylon)", "顺滑微光泽合成纤维"),
            ("NEON_GLOW", "霓虹发光线缆 (Neon Glow)", "带自发光的科技光纤"),
        ],
        default="HEMP_ROPE",
        update=lambda self, ctx: on_material_preset_change(self, ctx),
    )
    material_color: FloatVectorProperty(
        name="Base Color",
        subtype="COLOR",
        size=4,
        default=(0.68, 0.52, 0.34, 1.0),
        min=0.0,
        max=1.0,
        update=lambda self, ctx: on_material_prop_realtime_update(self, ctx),
    )
    material_roughness: FloatProperty(
        name="Roughness",
        default=0.72,
        min=0.0,
        max=1.0,
        update=lambda self, ctx: on_material_prop_realtime_update(self, ctx),
    )
    material_metallic: FloatProperty(
        name="Metallic",
        default=0.0,
        min=0.0,
        max=1.0,
        update=lambda self, ctx: on_material_prop_realtime_update(self, ctx),
    )
    material_emission_strength: FloatProperty(
        name="Emission Strength",
        default=0.0,
        min=0.0,
        max=50.0,
        update=lambda self, ctx: on_material_prop_realtime_update(self, ctx),
    )
    material_per_strand_tint: BoolProperty(
        name="Per-Strand Hue Variation",
        default=False,
        update=lambda self, ctx: on_material_prop_realtime_update(self, ctx),
    )


class RopeStudio5XProps(bpy.types.PropertyGroup):
    ui_lang: EnumProperty(
        name="Language",
        items=[
            ("ZH", "中文", "简体中文界面"),
            ("EN", "English", "English UI"),
        ],
        default="ZH",
    )
    realtime_preview: BoolProperty(name="Realtime Preview", default=True)
    models: CollectionProperty(type=RopeModelSettings)
    active_model_index: IntProperty(name="Active Rope Model", default=0)


def get_or_create_collection(name: str) -> bpy.types.Collection:
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
        scene_col = bpy.context.scene.collection
        if col not in list(scene_col.children_recursive):
            scene_col.children.link(col)
        return col
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def get_or_create_path_curve(model: RopeModelSettings) -> bpy.types.Object:
    # v1.9.0：绑定状态下由独立控制曲线驱动，原始目标曲线保持不变。
    if getattr(model, "rig_enabled", False):
        rig_curve = getattr(model, "rig_curve", None)
        if rig_curve is not None and rig_curve.type == "CURVE":
            return rig_curve
    if model.target_curve is not None and model.target_curve.type == "CURVE":
        return model.target_curve

    auto_name = f"{model.base_name}_Path"
    if auto_name in bpy.data.objects and bpy.data.objects[auto_name].type == "CURVE":
        return bpy.data.objects[auto_name]

    curve_data = bpy.data.curves.new(name=f"{model.base_name}_PathData", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 24

    spline = curve_data.splines.new("BEZIER")
    points = [
        (0.0, 0.0, 0.0),
        (0.6, 0.2, 0.25),
        (1.3, -0.25, 0.55),
        (2.0, 0.1, 0.8),
        (2.7, -0.1, 1.05),
    ]
    spline.bezier_points.add(len(points) - 1)
    for i, co in enumerate(points):
        bp = spline.bezier_points[i]
        bp.co = Vector(co)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"

    col = get_or_create_collection(f"{model.base_name}_Strands")
    curve_obj = bpy.data.objects.new(auto_name, curve_data)
    col.objects.link(curve_obj)
    return curve_obj


def get_curve_total_length(curve_obj: bpy.types.Object) -> float:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = curve_obj.evaluated_get(depsgraph)
    mesh_tmp = eval_obj.to_mesh(depsgraph=depsgraph)
    try:
        if len(mesh_tmp.vertices) < 2:
            return 0.0
        verts = [eval_obj.matrix_world @ v.co for v in mesh_tmp.vertices]
        total = 0.0
        for i in range(1, len(verts)):
            total += (verts[i] - verts[i - 1]).length
        is_cyclic = any(getattr(sp, "use_cyclic_u", False) for sp in curve_obj.data.splines)
        if is_cyclic and (verts[-1] - verts[0]).length > 1e-5:
            total += (verts[0] - verts[-1]).length
        return total
    finally:
        eval_obj.to_mesh_clear()


def sample_curve_frames_by_length(curve_obj: bpy.types.Object, samples: int, target_length: float, root_props=None):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = curve_obj.evaluated_get(depsgraph)
    mesh_tmp = eval_obj.to_mesh(depsgraph=depsgraph)

    try:
        if len(mesh_tmp.vertices) < 2:
            raise ValueError(tr("err_curve_verts", root_props))

        verts = [eval_obj.matrix_world @ v.co for v in mesh_tmp.vertices]
        is_cyclic = any(getattr(sp, "use_cyclic_u", False) for sp in curve_obj.data.splines)
        if is_cyclic and (verts[-1] - verts[0]).length > 1e-5:
            verts.append(verts[0].copy())

        cum_len = [0.0]
        for i in range(1, len(verts)):
            cum_len.append(cum_len[-1] + (verts[i] - verts[i - 1]).length)

        total_curve_len = cum_len[-1]
        if total_curve_len < 1e-6:
            raise ValueError(tr("err_curve_short", root_props))

        # 绳长超过曲线长度时延长路径：开放曲线沿末端切线直线延伸，闭合曲线绕圈重复
        if target_length > total_curve_len + 1e-6:
            if is_cyclic:
                loop_verts = list(verts)
                acc = total_curve_len
                guard = 0
                while acc < target_length and guard < 2000:
                    verts.extend(v.copy() for v in loop_verts[1:])
                    acc += total_curve_len
                    guard += 1
            else:
                end_dir = Vector((0.0, 0.0, 1.0))
                for k in range(len(verts) - 1, 0, -1):
                    d = verts[k] - verts[k - 1]
                    if d.length > 1e-8:
                        end_dir = d.normalized()
                        break
                verts.append(verts[-1] + end_dir * (target_length - total_curve_len))
            cum_len = [0.0]
            for i in range(1, len(verts)):
                cum_len.append(cum_len[-1] + (verts[i] - verts[i - 1]).length)
            total_curve_len = cum_len[-1]

        active_len = max(0.01, min(total_curve_len, target_length))
        is_full_loop = is_cyclic and abs(active_len - total_curve_len) <= max(1e-4, total_curve_len * 1e-4)

        positions = []
        v_idx = 0
        for s in range(samples + 1):
            if is_full_loop and s == samples:
                positions.append((verts[0].copy(), active_len))
                continue

            target_d = active_len * (s / samples)
            while v_idx < len(cum_len) - 2 and cum_len[v_idx + 1] < target_d:
                v_idx += 1
            seg_len = cum_len[v_idx + 1] - cum_len[v_idx]
            t = 0.0 if seg_len < 1e-8 else (target_d - cum_len[v_idx]) / seg_len
            p = verts[v_idx].lerp(verts[v_idx + 1], t)
            positions.append((p, target_d))
    finally:
        eval_obj.to_mesh_clear()

    frames = []
    prev_normal = None
    n_pts = len(positions)
    for i, (pos, dist) in enumerate(positions):
        if is_full_loop:
            prev_p = positions[(i - 1) % (n_pts - 1)][0]
            next_p = positions[(i + 1) % (n_pts - 1)][0]
            tangent = (next_p - prev_p).normalized()
        else:
            if i == 0:
                tangent = (positions[1][0] - pos).normalized()
            elif i == n_pts - 1:
                tangent = (pos - positions[i - 1][0]).normalized()
            else:
                tangent = (positions[i + 1][0] - positions[i - 1][0]).normalized()

        if prev_normal is None:
            ref = Vector((0.0, 0.0, 1.0))
            if abs(tangent.dot(ref)) > 0.92:
                ref = Vector((1.0, 0.0, 0.0))
            normal = tangent.cross(ref).normalized()
        else:
            normal = prev_normal - tangent * prev_normal.dot(tangent)
            if normal.length < 1e-6:
                ref = Vector((0.0, 0.0, 1.0))
                if abs(tangent.dot(ref)) > 0.92:
                    ref = Vector((1.0, 0.0, 0.0))
                normal = tangent.cross(ref).normalized()
            else:
                normal.normalize()

        binormal = tangent.cross(normal).normalized()
        prev_normal = normal
        frames.append((pos, dist, tangent, normal, binormal, is_full_loop))

    # 闭环：平行传输的法线绕一圈后与起点法线存在夹角(holonomy)，把它均匀分摊回去，保证首尾环重合
    if is_full_loop and len(frames) > 2:
        t_end = frames[-1][2]
        n_first = frames[0][3]
        n_last = frames[-1][3]
        phi = math.atan2(n_last.cross(n_first).dot(t_end), n_last.dot(n_first))
        total_d = frames[-1][1]
        if abs(phi) > 1e-6 and total_d > 1e-8:
            fixed = []
            for pos_f, dist_f, tan_f, nor_f, _bin_f, loop_f in frames:
                rot = Matrix.Rotation(phi * (dist_f / total_d), 3, tan_f)
                nor2 = (rot @ nor_f).normalized()
                bin2 = tan_f.cross(nor2).normalized()
                fixed.append((pos_f, dist_f, tan_f, nor2, bin2, loop_f))
            frames = fixed

    return frames


def align_twists_for_closed_loop(twists_per_meter: float, active_len: float) -> float:
    if active_len <= 1e-6 or abs(twists_per_meter) < 1e-6:
        return twists_per_meter
    raw_turns = twists_per_meter * active_len
    aligned_turns = round(raw_turns)
    if aligned_turns == 0:
        aligned_turns = 1 if raw_turns >= 0 else -1
    return aligned_turns / active_len


def build_single_strand_mesh_data(
    mesh_name: str,
    frames,
    strand_idx: int,
    strand_count: int,
    helix_radius: float,
    strand_radius: float,
    effective_twists_per_meter: float,
    extra_spin_angle: float,
    phase_offset_rad: float,
    path_samples: int,
    ring_segments: int,
    align_closed_loop: bool,
    cap_ends: bool = True,
    force_caps: bool = False,
):
    vertices = []
    faces = []
    base_phase = (2.0 * math.pi * strand_idx) / max(1, strand_count) + extra_spin_angle + phase_offset_rad

    active_len = frames[-1][1] if frames else 0.0
    is_full_loop = frames[0][5] if frames else False
    twists_used = (
        align_twists_for_closed_loop(effective_twists_per_meter, active_len)
        if (align_closed_loop and is_full_loop)
        else effective_twists_per_meter
    )

    strand_centers = []
    for idx, (pos, dist, _tan, normal, binormal, loop_flag) in enumerate(frames):
        if loop_flag and idx == path_samples:
            angle = base_phase
        else:
            angle = base_phase + dist * twists_used * 2.0 * math.pi

        center_offset = normal * (math.cos(angle) * helix_radius) + binormal * (
            math.sin(angle) * helix_radius
        )
        strand_center = pos + center_offset
        strand_centers.append(strand_center)

        for r in range(ring_segments):
            theta = (2.0 * math.pi * r) / ring_segments
            radial_dir = normal * math.cos(theta) + binormal * math.sin(theta)
            pt = strand_center + radial_dir * strand_radius
            vertices.append(pt)

    for i in range(path_samples):
        ring_a = i * ring_segments
        ring_b = (i + 1) * ring_segments
        for r in range(ring_segments):
            r_next = (r + 1) % ring_segments
            faces.append((ring_a + r, ring_a + r_next, ring_b + r_next, ring_b + r))

    if cap_ends and (force_caps or not (align_closed_loop and is_full_loop)) and len(strand_centers) >= 2:
        start_center_idx = len(vertices)
        vertices.append(strand_centers[0])
        for r in range(ring_segments):
            r_next = (r + 1) % ring_segments
            faces.append((start_center_idx, r_next, r))

        end_center_idx = len(vertices)
        vertices.append(strand_centers[-1])
        last_ring = path_samples * ring_segments
        for r in range(ring_segments):
            r_next = (r + 1) % ring_segments
            faces.append((end_center_idx, last_ring + r, last_ring + r_next))

    mesh = bpy.data.meshes.new(mesh_name)
    mesh.from_pydata([tuple(v) for v in vertices], [], faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    return mesh


def ensure_strand_objects(model: RopeModelSettings, col: bpy.types.Collection):
    strand_objs = []
    for s_idx in range(model.strand_count):
        obj_name = f"{model.base_name}_Strand_{s_idx + 1:02d}"
        if obj_name in bpy.data.objects:
            obj = bpy.data.objects[obj_name]
        else:
            empty_mesh = bpy.data.meshes.new(f"{obj_name}_Mesh")
            obj = bpy.data.objects.new(obj_name, empty_mesh)
            col.objects.link(obj)

        subsurf_name = "Strand_Subsurf"
        if model.add_subsurf:
            mod = obj.modifiers.get(subsurf_name)
            if mod is None:
                mod = obj.modifiers.new(name=subsurf_name, type="SUBSURF")
            mod.levels = model.subsurf_levels
            mod.render_levels = model.subsurf_levels
        else:
            mod = obj.modifiers.get(subsurf_name)
            if mod is not None:
                obj.modifiers.remove(mod)

        strand_objs.append(obj)

    prefix = f"{model.base_name}_Strand_"
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix) and obj not in strand_objs:
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh and mesh.users == 0:
                bpy.data.meshes.remove(mesh)

    return strand_objs


def rebuild_model_strands(model: RopeModelSettings, root_props):
    sync_per_strand_items(model)
    model.last_synced_prefix = model.base_name
    col = get_or_create_collection(f"{model.base_name}_Strands")
    path_obj = get_or_create_path_curve(model)
    strand_objs = ensure_strand_objects(model, col)

    effective_twists = model.twists_per_meter * model.anim_twist_factor
    spin_rad = math.radians(model.anim_spin_deg)
    base_len = max(0.01, model.rope_length * model.grow_progress)

    for s_idx, obj in enumerate(strand_objs):
        item = model.per_strand_items[s_idx]
        strand_len = max(0.01, base_len * item.length_scale)
        frames = sample_curve_frames_by_length(path_obj, model.path_samples, strand_len, root_props=root_props)

        old_mesh = obj.data
        new_mesh = build_single_strand_mesh_data(
            mesh_name=f"{obj.name}_Mesh",
            frames=frames,
            strand_idx=s_idx,
            strand_count=model.strand_count,
            helix_radius=model.helix_radius * item.helix_scale,
            strand_radius=model.strand_radius * item.radius_scale,
            effective_twists_per_meter=effective_twists,
            extra_spin_angle=spin_rad,
            phase_offset_rad=math.radians(item.phase_offset_deg),
            path_samples=model.path_samples,
            ring_segments=model.ring_segments,
            align_closed_loop=model.align_closed_loop,
            cap_ends=model.cap_ends,
        )
        prev_mats = [m for m in old_mesh.materials] if old_mesh else []
        obj.data = new_mesh
        if "rope5_baked" in obj.keys():
            del obj["rope5_baked"]
        for m in prev_mats:
            if m is not None:
                obj.data.materials.append(m)
        if getattr(model, "bone_rig_enabled", False) and getattr(model, "bone_rig_object", None):
            apply_rope_bone_weights(obj, model, model.bone_rig_object)
        if old_mesh and old_mesh.users == 0:
            bpy.data.meshes.remove(old_mesh)

    ensure_render_visibility_and_setup(model)
    return strand_objs


def iter_grid_coords(model: RopeModelSettings):
    cx = model.matrix_count_x
    cy = model.matrix_count_y
    cz = model.matrix_count_z
    off_x = (cx - 1) * 0.5 if model.matrix_center else 0.0
    off_y = (cy - 1) * 0.5 if model.matrix_center else 0.0
    off_z = (cz - 1) * 0.5 if model.matrix_center else 0.0

    seq = 0
    for iz in range(cz):
        for iy in range(cy):
            for ix in range(cx):
                key = f"{ix}_{iy}_{iz}"
                pos = Vector((
                    (ix - off_x) * model.matrix_step[0],
                    (iy - off_y) * model.matrix_step[1],
                    (iz - off_z) * model.matrix_step[2],
                ))
                yield seq, ix, iy, iz, key, pos
                seq += 1


def sync_matrix_items_from_grid(model: RopeModelSettings):
    """按当前 XYZ 矩阵网格同步 matrix_items，保留已有自定义微调"""
    desired = list(iter_grid_coords(model))
    desired_keys = {d[4] for d in desired}

    # 移除不再存在于网格中的槽位（从后往前删）
    for i in range(len(model.matrix_items) - 1, -1, -1):
        it = model.matrix_items[i]
        if it.slot_key and it.slot_key not in desired_keys:
            model.matrix_items.remove(i)

    # 补充缺失槽位并更新索引
    index_by_key = {it.slot_key: i for i, it in enumerate(model.matrix_items) if it.slot_key}
    for seq, ix, iy, iz, key, _pos in desired:
        if key in index_by_key:
            it = model.matrix_items[index_by_key[key]]
        else:
            it = model.matrix_items.add()
            it.slot_key = key
            it.enabled = True
            it.custom_scale = (1.0, 1.0, 1.0)
        it.seq_index = seq
        it.grid_x = ix
        it.grid_y = iy
        it.grid_z = iz

    if len(model.matrix_items) > 0:
        model.active_matrix_index = max(0, min(model.active_matrix_index, len(model.matrix_items) - 1))
    else:
        model.active_matrix_index = 0


def clear_matrix_objects(model: RopeModelSettings):
    prefix = f"{model.base_name}_Mat_"
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix):
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh and mesh.users == 0:
                bpy.data.meshes.remove(mesh)
    mcol = bpy.data.collections.get(f"{model.base_name}_Matrix")
    if mcol is not None and len(mcol.objects) == 0:
        bpy.data.collections.remove(mcol)


def get_or_create_shared_master_mesh(model: RopeModelSettings, path_obj: bpy.types.Object, root_props) -> bpy.types.Mesh:
    """所有常规虚拟矩阵项共享这一份主绳网格，只占 1 份网格内存"""
    master_name = f"{model.base_name}_Master_Mesh"
    base_len = max(0.01, model.rope_length * model.grow_progress)
    effective_twists = model.twists_per_meter * model.anim_twist_factor
    spin_rad = math.radians(model.anim_spin_deg)

    all_verts = []
    all_faces = []
    for s_idx in range(model.strand_count):
        s_item = model.per_strand_items[s_idx] if s_idx < len(model.per_strand_items) else None
        len_scale = s_item.length_scale if s_item else 1.0
        rad_scale = s_item.radius_scale if s_item else 1.0
        hel_scale = s_item.helix_scale if s_item else 1.0
        phase_deg = s_item.phase_offset_deg if s_item else 0.0

        strand_len = max(0.01, base_len * len_scale)
        frames = sample_curve_frames_by_length(path_obj, model.path_samples, strand_len, root_props=root_props)
        tmp_mesh = build_single_strand_mesh_data(
            mesh_name="tmp_master_strand",
            frames=frames,
            strand_idx=s_idx,
            strand_count=model.strand_count,
            helix_radius=model.helix_radius * hel_scale,
            strand_radius=model.strand_radius * rad_scale,
            effective_twists_per_meter=effective_twists,
            extra_spin_angle=spin_rad,
            phase_offset_rad=math.radians(phase_deg),
            path_samples=model.path_samples,
            ring_segments=model.ring_segments,
            align_closed_loop=model.align_closed_loop,
            cap_ends=model.cap_ends,
        )
        vert_offset = len(all_verts)
        for v in tmp_mesh.vertices:
            all_verts.append(tuple(v.co))
        for p in tmp_mesh.polygons:
            all_faces.append(tuple(idx + vert_offset for idx in p.vertices))
        bpy.data.meshes.remove(tmp_mesh)

    old_master = bpy.data.meshes.get(master_name)
    new_master = bpy.data.meshes.new(master_name)
    new_master.from_pydata(all_verts, [], all_faces)
    new_master.update()
    for poly in new_master.polygons:
        poly.use_smooth = True

    if old_master is not None:
        for obj in bpy.data.objects:
            if obj.data == old_master:
                obj.data = new_master
        if old_master.users == 0:
            bpy.data.meshes.remove(old_master)

    return new_master


def item_needs_custom_mesh(model: RopeModelSettings, item: MatrixCopyItem) -> bool:
    """仅当设置了扭转/相位/生长偏移时才建专属网格；位置/旋转/缩放仅改物体变换"""
    return (
        abs(item.custom_twist_offset) > 1e-5
        or abs(item.custom_phase_offset_deg) > 1e-5
        or abs(item.custom_grow_offset) > 1e-5
        or abs(model.matrix_twist_step) > 1e-5
        or abs(model.matrix_phase_step_deg) > 1e-5
        or abs(model.matrix_grow_step) > 1e-5
    )


def build_combined_strand_mesh_for_matrix(
    mesh_name: str,
    path_obj: bpy.types.Object,
    model: RopeModelSettings,
    item: MatrixCopyItem,
    root_props,
):
    grow_val = max(0.01, min(1.0, model.grow_progress + item.custom_grow_offset + item.seq_index * model.matrix_grow_step))
    base_len = max(0.01, model.rope_length * grow_val)

    twist_mult = model.anim_twist_factor + item.custom_twist_offset + item.seq_index * model.matrix_twist_step
    effective_twists = model.twists_per_meter * twist_mult

    spin_deg = (
        model.anim_spin_deg
        + item.custom_phase_offset_deg
        + item.seq_index * model.matrix_phase_step_deg
    )
    spin_rad = math.radians(spin_deg)

    all_verts = []
    all_faces = []

    for s_idx in range(model.strand_count):
        s_item = model.per_strand_items[s_idx] if s_idx < len(model.per_strand_items) else None
        len_scale = s_item.length_scale if s_item else 1.0
        rad_scale = s_item.radius_scale if s_item else 1.0
        hel_scale = s_item.helix_scale if s_item else 1.0
        phase_deg = s_item.phase_offset_deg if s_item else 0.0

        strand_len = max(0.01, base_len * len_scale)
        frames = sample_curve_frames_by_length(path_obj, model.path_samples, strand_len, root_props=root_props)

        tmp_mesh = build_single_strand_mesh_data(
            mesh_name="tmp_mat_strand",
            frames=frames,
            strand_idx=s_idx,
            strand_count=model.strand_count,
            helix_radius=model.helix_radius * hel_scale,
            strand_radius=model.strand_radius * rad_scale,
            effective_twists_per_meter=effective_twists,
            extra_spin_angle=spin_rad,
            phase_offset_rad=math.radians(phase_deg),
            path_samples=model.path_samples,
            ring_segments=model.ring_segments,
            align_closed_loop=model.align_closed_loop,
            cap_ends=model.cap_ends,
        )
        vert_offset = len(all_verts)
        for v in tmp_mesh.vertices:
            all_verts.append(tuple(v.co))
        for p in tmp_mesh.polygons:
            all_faces.append(tuple(idx + vert_offset for idx in p.vertices))
        bpy.data.meshes.remove(tmp_mesh)

    mesh = bpy.data.meshes.new(mesh_name)
    mesh.from_pydata(all_verts, [], all_faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    return mesh



def collect_model_strand_materials(model: RopeModelSettings):
    """获取当前模型各绳股（_Strand_）已绑定的材质列表"""
    strand_prefix = f"{model.base_name}_Strand_"
    strand_objs = sorted(
        [obj for obj in bpy.data.objects if obj.name.startswith(strand_prefix) and obj.type == "MESH"],
        key=lambda o: o.name,
    )
    per_strand_mats = []
    fallback_mats = []
    for obj in strand_objs:
        mats = [m for m in obj.data.materials if m is not None] if obj.data else []
        per_strand_mats.append(mats)
        if mats and not fallback_mats:
            fallback_mats = mats
    if not fallback_mats:
        base_mat = bpy.data.materials.get(f"{model.base_name}_Material")
        if base_mat is not None:
            fallback_mats = [base_mat]
    return strand_objs, per_strand_mats, fallback_mats


def sync_materials_to_matrix_objects(model: RopeModelSettings, matrix_objs=None):
    """将主绳股（_Strand_）或已有矩阵物体的材质同步到所有矩阵副本（_Mat_）"""
    mat_prefix = f"{model.base_name}_Mat_"
    if matrix_objs is None:
        matrix_objs = sorted(
            [obj for obj in bpy.data.objects if obj.name.startswith(mat_prefix) and obj.type == "MESH"],
            key=lambda o: o.name,
        )
    if not matrix_objs:
        return

    _strands, per_strand_mats, fallback_mats = collect_model_strand_materials(model)
    if not fallback_mats:
        for m_obj in matrix_objs:
            if m_obj.data and len(m_obj.data.materials) > 0:
                fallback_mats = [m for m in m_obj.data.materials if m is not None]
                if fallback_mats:
                    break

    if not fallback_mats:
        return

    for idx, m_obj in enumerate(matrix_objs):
        if m_obj.data is None:
            continue
        chosen_mats = (
            per_strand_mats[idx % len(per_strand_mats)]
            if (per_strand_mats and len(per_strand_mats[idx % len(per_strand_mats)]) > 0)
            else fallback_mats
        )
        m_obj.data.materials.clear()
        for m in chosen_mats:
            if m is not None:
                m_obj.data.materials.append(m)


def apply_matrix_transforms_fast(model: RopeModelSettings):
    """仅更新虚拟矩阵物体的位置、旋转与缩放，不重建网格"""
    grid_pos_map = {key: pos for _seq, _ix, _iy, _iz, key, pos in iter_grid_coords(model)}
    for item in model.matrix_items:
        obj_name = f"{model.base_name}_Mat_{item.seq_index + 1:03d}"
        obj = bpy.data.objects.get(obj_name)
        if obj is None:
            continue
        obj.hide_set(not item.enabled)
        obj.hide_render = not item.enabled
        if not item.enabled:
            continue

        base_pos = grid_pos_map.get(item.slot_key, Vector((0.0, 0.0, 0.0)))
        obj.location = base_pos + Vector(item.custom_pos)

        rot_x = math.radians(item.custom_rot_deg[0] + item.seq_index * model.matrix_rot_step_deg[0])
        rot_y = math.radians(item.custom_rot_deg[1] + item.seq_index * model.matrix_rot_step_deg[1])
        rot_z = math.radians(item.custom_rot_deg[2] + item.seq_index * model.matrix_rot_step_deg[2])
        obj.rotation_euler = Euler((rot_x, rot_y, rot_z), "XYZ")

        sc_x = max(0.01, item.custom_scale[0] * (1.0 + item.seq_index * model.matrix_scale_step[0]))
        sc_y = max(0.01, item.custom_scale[1] * (1.0 + item.seq_index * model.matrix_scale_step[1]))
        sc_z = max(0.01, item.custom_scale[2] * (1.0 + item.seq_index * model.matrix_scale_step[2]))
        obj.scale = (sc_x, sc_y, sc_z)


def rebuild_matrix_copies(model: RopeModelSettings, root_props):
    """生成/更新轻量虚拟矩阵：常规项共享同一份主绳网格，省内存且不卡顿"""
    sync_per_strand_items(model)
    sync_matrix_items_from_grid(model)

    mcol = get_or_create_collection(f"{model.base_name}_Matrix")
    path_obj = get_or_create_path_curve(model)

    any_custom_mesh = any(item_needs_custom_mesh(model, it) for it in model.matrix_items if it.enabled)
    shared_master = None
    if any(it.enabled and not item_needs_custom_mesh(model, it) for it in model.matrix_items) or not any_custom_mesh:
        shared_master = get_or_create_shared_master_mesh(model, path_obj, root_props)

    grid_pos_map = {key: pos for _seq, _ix, _iy, _iz, key, pos in iter_grid_coords(model)}
    active_objs = []

    for item in model.matrix_items:
        obj_name = f"{model.base_name}_Mat_{item.seq_index + 1:03d}"
        if not item.enabled:
            if obj_name in bpy.data.objects:
                old_obj = bpy.data.objects[obj_name]
                old_obj.hide_set(True)
                old_obj.hide_render = True
            continue

        if obj_name in bpy.data.objects:
            obj = bpy.data.objects[obj_name]
        else:
            init_mesh = shared_master if shared_master is not None else bpy.data.meshes.new(f"{obj_name}_Mesh")
            obj = bpy.data.objects.new(obj_name, init_mesh)
            mcol.objects.link(obj)

        obj.hide_set(False)
        obj.hide_render = False

        subsurf_name = "Matrix_Subsurf"
        if model.add_subsurf:
            mod = obj.modifiers.get(subsurf_name)
            if mod is None:
                mod = obj.modifiers.new(name=subsurf_name, type="SUBSURF")
            mod.levels = model.subsurf_levels
            mod.render_levels = model.subsurf_levels
        else:
            mod = obj.modifiers.get(subsurf_name)
            if mod is not None:
                obj.modifiers.remove(mod)

        if item_needs_custom_mesh(model, item):
            old_mesh = obj.data
            new_mesh = build_combined_strand_mesh_for_matrix(
                mesh_name=f"{obj.name}_CustomMesh",
                path_obj=path_obj,
                model=model,
                item=item,
                root_props=root_props,
            )
            obj.data = new_mesh
            if old_mesh and old_mesh != shared_master and old_mesh.users == 0:
                bpy.data.meshes.remove(old_mesh)
        else:
            old_mesh = obj.data
            if shared_master is not None and obj.data != shared_master:
                obj.data = shared_master
                if old_mesh and old_mesh.users == 0:
                    bpy.data.meshes.remove(old_mesh)

        base_pos = grid_pos_map.get(item.slot_key, Vector((0.0, 0.0, 0.0)))
        obj.location = base_pos + Vector(item.custom_pos)

        rot_x = math.radians(item.custom_rot_deg[0] + item.seq_index * model.matrix_rot_step_deg[0])
        rot_y = math.radians(item.custom_rot_deg[1] + item.seq_index * model.matrix_rot_step_deg[1])
        rot_z = math.radians(item.custom_rot_deg[2] + item.seq_index * model.matrix_rot_step_deg[2])
        obj.rotation_euler = Euler((rot_x, rot_y, rot_z), "XYZ")

        sc_x = max(0.01, item.custom_scale[0] * (1.0 + item.seq_index * model.matrix_scale_step[0]))
        sc_y = max(0.01, item.custom_scale[1] * (1.0 + item.seq_index * model.matrix_scale_step[1]))
        sc_z = max(0.01, item.custom_scale[2] * (1.0 + item.seq_index * model.matrix_scale_step[2]))
        obj.scale = (sc_x, sc_y, sc_z)

        active_objs.append(obj)

    prefix = f"{model.base_name}_Mat_"
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix) and obj not in active_objs:
            if not any(it.slot_key and f"{model.base_name}_Mat_{it.seq_index + 1:03d}" == obj.name for it in model.matrix_items):
                mesh = obj.data
                bpy.data.objects.remove(obj, do_unlink=True)
                if mesh and mesh.users == 0:
                    bpy.data.meshes.remove(mesh)

    sync_materials_to_matrix_objects(model, active_objs)
    ensure_render_visibility_and_setup(model)
    return active_objs


def find_next_available_prefix(root_props, base_prefix: str) -> str:
    root = base_prefix.rstrip("_")
    used_names = {m.base_name for m in root_props.models}
    idx = 2
    while True:
        candidate = f"{root}_{idx:02d}"
        exists = (
            candidate in used_names
            or any(
                obj.name.startswith(f"{candidate}_Strand_")
                or obj.name.startswith(f"{candidate}_Mat_")
                or obj.name == f"{candidate}_Path"
                for obj in bpy.data.objects
            )
            or (f"{candidate}_Strands" in bpy.data.collections)
            or (f"{candidate}_Matrix" in bpy.data.collections)
        )
        if not exists:
            return candidate
        idx += 1


class ROPE5_UL_ModelList(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        curve_label = item.target_curve.name if item.target_curve else "Auto/None"
        row = layout.row(align=True)
        row.label(text=f"{item.base_name}  ({item.strand_count}股 | {curve_label})", icon="CURVE_DATA")


class ROPE5_UL_MatrixList(bpy.types.UIList):
    """矩阵副本列表，点击任一项可单独调整位置/旋转/缩放/扭转/相位/生长"""

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        row.prop(item, "enabled", text="")
        has_override = (
            Vector(item.custom_pos).length > 1e-5
            or Vector(item.custom_rot_deg).length > 1e-5
            or (Vector(item.custom_scale) - Vector((1.0, 1.0, 1.0))).length > 1e-5
            or abs(item.custom_twist_offset) > 1e-5
            or abs(item.custom_phase_offset_deg) > 1e-5
            or abs(item.custom_grow_offset) > 1e-5
        )
        tag = " [已调]" if has_override else ""
        row.label(
            text=f"#{index + 1:02d} ({item.grid_x},{item.grid_y},{item.grid_z}){tag}",
            icon="MOD_ARRAY",
        )


class ROPE5_OT_GenerateMatrix(bpy.types.Operator):
    """生成或刷新当前绳索模型的矩阵复制排列"""

    bl_idname = "rope5.generate_matrix"
    bl_label = "Build / Update Matrix Copies"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            self.report({"ERROR"}, tr("err_no_props", None))
            return {"CANCELLED"}
        _UPDATING_FLAG = True
        try:
            model.matrix_enabled = True
            if not has_existing_strands(model):
                rebuild_model_strands(model, root_props)
            objs = rebuild_matrix_copies(model, root_props)
            self.report({"INFO"}, tr("info_matrix_gen", root_props, count=len(objs)))
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        finally:
            _UPDATING_FLAG = False


class ROPE5_OT_ClearMatrix(bpy.types.Operator):
    """清除当前绳索模型的所有矩阵副本物体"""

    bl_idname = "rope5.clear_matrix"
    bl_label = "Clear Matrix Copies"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return {"CANCELLED"}
        _UPDATING_FLAG = True
        try:
            model.matrix_enabled = False
            clear_matrix_objects(model)
            self.report({"INFO"}, tr("info_matrix_clr", root_props, name=model.base_name))
            return {"FINISHED"}
        finally:
            _UPDATING_FLAG = False


class ROPE5_OT_ResetMatrixItem(bpy.types.Operator):
    """重置当前选中矩阵副本的单独调整参数"""

    bl_idname = "rope5.reset_matrix_item"
    bl_label = "Reset Custom Offset"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None or len(model.matrix_items) == 0:
            return {"CANCELLED"}
        idx = max(0, min(model.active_matrix_index, len(model.matrix_items) - 1))
        item = model.matrix_items[idx]
        _UPDATING_FLAG = True
        try:
            item.enabled = True
            item.custom_pos = (0.0, 0.0, 0.0)
            item.custom_rot_deg = (0.0, 0.0, 0.0)
            item.custom_scale = (1.0, 1.0, 1.0)
            item.custom_twist_offset = 0.0
            item.custom_phase_offset_deg = 0.0
            item.custom_grow_offset = 0.0
            if root_props.realtime_preview:
                rebuild_matrix_copies(model, root_props)
            self.report({"INFO"}, tr("info_matrix_reset", root_props, idx=idx + 1))
            return {"FINISHED"}
        finally:
            _UPDATING_FLAG = False


class ROPE5_OT_RemoveMatrixItem(bpy.types.Operator):
    """移除当前选中的单个矩阵副本项"""

    bl_idname = "rope5.remove_matrix_item"
    bl_label = "Remove Copy"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None or len(model.matrix_items) == 0:
            return {"CANCELLED"}
        idx = max(0, min(model.active_matrix_index, len(model.matrix_items) - 1))
        _UPDATING_FLAG = True
        try:
            model.matrix_items[idx].enabled = False
            model.active_matrix_index = idx
            apply_matrix_transforms_fast(model)
            return {"FINISHED"}
        finally:
            _UPDATING_FLAG = False


class ROPE5_OT_CreateNewModel(bpy.types.Operator):
    bl_idname = "rope5.create_new_model"
    bl_label = "New Rope Model"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        if root_props is None:
            self.report({"ERROR"}, tr("err_no_props", None))
            return {"CANCELLED"}

        ensure_default_model_exists(root_props)
        cur_model = get_active_model(root_props)
        base_seed = cur_model.base_name if cur_model else "Rope"
        new_prefix = find_next_available_prefix(root_props, base_seed)

        _UPDATING_FLAG = True
        try:
            new_model = root_props.models.add()
            new_model.base_name = new_prefix
            new_model.last_synced_prefix = new_prefix
            new_model.target_curve = None
            sync_per_strand_items(new_model)
            root_props.active_model_index = len(root_props.models) - 1
            self.report({"INFO"}, tr("info_new_model", root_props, name=new_prefix))
            return {"FINISHED"}
        finally:
            _UPDATING_FLAG = False


class ROPE5_OT_DeleteActiveModel(bpy.types.Operator):
    bl_idname = "rope5.delete_active_model"
    bl_label = "Delete Rope Model"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        if root_props is None:
            return {"CANCELLED"}

        if len(root_props.models) <= 1:
            self.report({"WARNING"}, tr("warn_last_model", root_props))
            return {"CANCELLED"}

        idx = root_props.active_model_index
        model = get_active_model(root_props)
        removed_name = model.base_name

        _UPDATING_FLAG = True
        try:
            for pfx in (f"{removed_name}_Strand_", f"{removed_name}_Mat_"):
                for obj in list(bpy.data.objects):
                    if obj.name.startswith(pfx):
                        mesh = obj.data
                        bpy.data.objects.remove(obj, do_unlink=True)
                        if mesh and mesh.users == 0:
                            bpy.data.meshes.remove(mesh)
            for cname in (f"{removed_name}_Strands", f"{removed_name}_Matrix"):
                col = bpy.data.collections.get(cname)
                if col is not None and len(col.objects) == 0:
                    bpy.data.collections.remove(col)

            root_props.models.remove(idx)
            root_props.active_model_index = max(0, min(idx, len(root_props.models) - 1))
            self.report({"INFO"}, tr("info_del_model", root_props, name=removed_name))
            return {"FINISHED"}
        finally:
            _UPDATING_FLAG = False


class ROPE5_OT_ToggleLang(bpy.types.Operator):
    bl_idname = "rope5.toggle_lang"
    bl_label = "Toggle Language"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        if root_props is None:
            return {"CANCELLED"}
        root_props.ui_lang = "EN" if root_props.ui_lang == "ZH" else "ZH"
        return {"FINISHED"}


class ROPE5_OT_KeySingleProp(bpy.types.Operator):
    bl_idname = "rope5.key_single_prop"
    bl_label = "K帧"
    bl_options = {"REGISTER", "UNDO"}

    target_path: StringProperty()
    strand_index: IntProperty(default=-1)
    matrix_item_index: IntProperty(default=-1)

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return {"CANCELLED"}

        frame = context.scene.frame_current
        if self.strand_index >= 0:
            sync_per_strand_items(model)
            if self.strand_index >= len(model.per_strand_items):
                return {"CANCELLED"}
            target = model.per_strand_items[self.strand_index]
        elif self.matrix_item_index >= 0:
            if self.matrix_item_index >= len(model.matrix_items):
                return {"CANCELLED"}
            target = model.matrix_items[self.matrix_item_index]
        else:
            target = model

        target.keyframe_insert(data_path=self.target_path, frame=frame)
        self.report({"INFO"}, tr("info_key", root_props, frame=frame, path=self.target_path))
        return {"FINISHED"}


def _weaving_set_keyframes(
    model,
    root_props,
    start_frame: int = 1,
    end_frame: int = 100,
    total_spin_deg: float = 720.0,
    stagger_factor: float = 0.25,
    auto_bake: bool = True,
):
    """一键生成沿着路径逐渐编织生长的关键帧动画（可选自动烘焙）"""
    scene = bpy.context.scene
    scene.frame_start = start_frame
    scene.frame_end = end_frame

    sync_per_strand_items(model)
    curve_obj = get_or_create_path_curve(model)
    total_len = get_curve_total_length(curve_obj)
    if total_len > 1e-5:
        model.rope_length = min(1000.0, total_len)

    # PropertyGroup 关键帧存储在所属 ID 数据块（Scene）的 scene.animation_data 上
    scene = bpy.context.scene
    if scene and scene.animation_data and scene.animation_data.action:
        model_path_prefix = _model_fcurve_prefix(model, root_props)
        remove_action_fcurves(
            scene.animation_data.action,
            lambda fc: (fc.data_path or "").startswith(model_path_prefix),
        )

    model.grow_progress = 0.02
    model.anim_spin_deg = 0.0
    model.keyframe_insert(data_path="grow_progress", frame=start_frame)
    model.keyframe_insert(data_path="anim_spin_deg", frame=start_frame)

    for idx, item in enumerate(model.per_strand_items):
        offset = idx * (stagger_factor / max(1, model.strand_count))
        item.length_scale = max(0.1, 1.0 - offset)
        item.keyframe_insert(data_path="length_scale", frame=start_frame)

    model.grow_progress = 1.0
    model.anim_spin_deg = total_spin_deg
    model.keyframe_insert(data_path="grow_progress", frame=end_frame)
    model.keyframe_insert(data_path="anim_spin_deg", frame=end_frame)

    for item in model.per_strand_items:
        item.length_scale = 1.0
        item.keyframe_insert(data_path="length_scale", frame=end_frame)

    if scene and scene.animation_data and scene.animation_data.action:
        model_path_prefix = _model_fcurve_prefix(model, root_props)
        for fc in iter_action_fcurves(scene.animation_data.action):
            dp = fc.data_path or ""
            if dp.startswith(model_path_prefix):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"

def setup_weaving_growth_animation(
    model,
    root_props,
    start_frame: int = 1,
    end_frame: int = 100,
    total_spin_deg: float = 720.0,
    stagger_factor: float = 0.25,
    auto_bake: bool = True,
):
    """一键生成编织生长动画；写属性/关键帧期间屏蔽 update 回调，避免每次赋值都重建网格"""
    global _UPDATING_FLAG
    _UPDATING_FLAG = True
    try:
        _weaving_set_keyframes(
            model, root_props,
            start_frame=start_frame,
            end_frame=end_frame,
            total_spin_deg=total_spin_deg,
            stagger_factor=stagger_factor,
        )
    finally:
        _UPDATING_FLAG = False

    rebuild_model_strands(model, root_props)
    if model.matrix_enabled or has_existing_matrix_copies(model):
        rebuild_matrix_copies(model, root_props)

    if auto_bake and end_frame > start_frame:
        bpy.ops.rope5.bake_animation()


class ROPE5_OT_GenerateWeavingAnim(bpy.types.Operator):
    """一键生成沿着路径逐渐编织生长动画并自动烘焙"""

    bl_idname = "rope5.generate_weaving_anim"
    bl_label = "Auto Weaving Growth Anim"
    bl_options = {"REGISTER", "UNDO"}

    start_frame: IntProperty(name="Start Frame", default=1, min=0, max=100000)
    end_frame: IntProperty(name="End Frame", default=100, min=1, max=100000)
    total_spin_deg: FloatProperty(name="Total Spin (deg)", default=720.0, min=-7200.0, max=7200.0)
    stagger_factor: FloatProperty(name="Strand Stagger", default=0.25, min=0.0, max=0.9)
    auto_bake: BoolProperty(name="Auto Bake Shape Keys", default=True)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=320)

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        layout.prop(self, "start_frame", text=tr("weave_start_frame", root_props))
        layout.prop(self, "end_frame", text=tr("weave_end_frame", root_props))
        layout.prop(self, "total_spin_deg", text=tr("weave_total_spin", root_props))
        layout.prop(self, "stagger_factor", text=tr("weave_stagger", root_props))
        layout.prop(self, "auto_bake", text=tr("weave_auto_bake", root_props))

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            self.report({"ERROR"}, tr("err_no_props", None))
            return {"CANCELLED"}
        if self.end_frame <= self.start_frame:
            self.report({"ERROR"}, tr("err_frame_range", root_props))
            return {"CANCELLED"}
        try:
            setup_weaving_growth_animation(
                model=model,
                root_props=root_props,
                start_frame=self.start_frame,
                end_frame=self.end_frame,
                total_spin_deg=self.total_spin_deg,
                stagger_factor=self.stagger_factor,
                auto_bake=self.auto_bake,
            )
            self.report({"INFO"}, tr("info_weave_done", root_props, start=self.start_frame, end=self.end_frame))
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}


class ROPE5_OT_AnimationPreset(bpy.types.Operator):
    """Generate editable keyframe animation from a preset. Baking is optional."""
    bl_idname = "rope5.animation_preset"
    bl_label = "应用动画预设"
    bl_options = {"REGISTER", "UNDO"}

    preset: EnumProperty(
        name="动画类型",
        items=[
            ("GROW_WEAVE", "01 生长编织", "绳索沿路径逐渐生长并同步旋转"),
            ("SPIN", "02 高速旋转", "保持长度，持续旋转绳索"),
            ("PULSE", "03 呼吸脉冲", "绳索长度周期性伸缩"),
            ("UNWIND", "04 反向解旋", "从紧密缠绕逐渐松开并反向旋转"),
            ("STRAND_REVEAL", "05 逐股展开", "各股绳索错落生长，形成编织展开效果"),
            ("TWIST_LOOP", "06 缠绕变化", "缠绕密度由疏到密再恢复"),
        ], default="GROW_WEAVE")
    start_frame: IntProperty(name="起始帧", default=1, min=0, max=100000)
    end_frame: IntProperty(name="结束帧", default=120, min=1, max=100000)
    spin_degrees: FloatProperty(name="总旋转角度", default=720.0, min=-7200.0, max=7200.0)
    twist_amount: FloatProperty(name="缠绕变化幅度", default=1.5, min=0.0, max=10.0)
    grow_min: FloatProperty(name="最小生长比例", default=0.08, min=0.01, max=1.0)
    stagger: FloatProperty(name="逐股错落强度", default=0.25, min=0.0, max=0.9)
    auto_bake: BoolProperty(name="生成后自动烘焙（烘焙后不再依赖实时参数）", default=False)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=390)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "preset")
        layout.prop(self, "start_frame")
        layout.prop(self, "end_frame")
        layout.prop(self, "spin_degrees")
        layout.prop(self, "twist_amount")
        layout.prop(self, "grow_min")
        layout.prop(self, "stagger")
        layout.prop(self, "auto_bake")
        layout.label(text="生成后可在时间轴 / Graph Editor 中继续编辑关键帧", icon="INFO")

    def execute(self, context):
        global _UPDATING_FLAG
        scene = context.scene
        root = getattr(scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None:
            self.report({"ERROR"}, "没有可用的绳索模型")
            return {"CANCELLED"}
        if self.end_frame <= self.start_frame:
            self.report({"ERROR"}, "结束帧必须大于起始帧")
            return {"CANCELLED"}

        sync_per_strand_items(model)
        # 删除当前模型已有曲线，避免重复叠加；其他模型动画不受影响。
        if scene.animation_data and scene.animation_data.action:
            prefix = _model_fcurve_prefix(model, root)
            remove_action_fcurves(scene.animation_data.action,
                                  lambda fc: (fc.data_path or "").startswith(prefix))

        a, b = self.start_frame, self.end_frame
        mid = (a + b) // 2
        scene.frame_start, scene.frame_end = a, b
        _UPDATING_FLAG = True
        try:
            # 所有预设统一从曲线头部开始生长，避免模型在起始帧已经从中段/全长出现。
            # grow_progress 控制沿目标曲线从起点向终点的可见长度。
            grow_start = max(0.01, min(1.0, self.grow_min))
            grow_end = 1.0

            if self.preset == "GROW_WEAVE":
                keys = [(a, "grow_progress", grow_start), (b, "grow_progress", grow_end),
                        (a, "anim_spin_deg", 0.0), (b, "anim_spin_deg", self.spin_degrees),
                        (a, "anim_twist_factor", 1.0), (b, "anim_twist_factor", 1.0 + self.twist_amount * 0.25)]
            elif self.preset == "SPIN":
                keys = [(a, "grow_progress", grow_start), (b, "grow_progress", grow_end),
                        (a, "anim_spin_deg", 0.0), (b, "anim_spin_deg", self.spin_degrees),
                        (a, "anim_twist_factor", 1.0), (b, "anim_twist_factor", 1.0)]
            elif self.preset == "PULSE":
                q1 = a + (b - a) // 4
                q3 = a + (b - a) * 3 // 4
                keys = [(a, "grow_progress", grow_start), (q1, "grow_progress", 1.0),
                        (mid, "grow_progress", 0.72), (q3, "grow_progress", 1.0),
                        (b, "grow_progress", 0.72),
                        (a, "anim_spin_deg", 0.0), (b, "anim_spin_deg", self.spin_degrees * 0.25)]
            elif self.preset == "UNWIND":
                keys = [(a, "grow_progress", grow_start), (b, "grow_progress", grow_end),
                        (a, "anim_spin_deg", 0.0), (b, "anim_spin_deg", -abs(self.spin_degrees)),
                        (a, "anim_twist_factor", 1.0 + self.twist_amount), (b, "anim_twist_factor", 0.35)]
            elif self.preset == "STRAND_REVEAL":
                keys = [(a, "grow_progress", grow_start), (b, "grow_progress", grow_end),
                        (a, "anim_spin_deg", 0.0), (b, "anim_spin_deg", self.spin_degrees * 0.5)]
            else:  # TWIST_LOOP
                keys = [(a, "grow_progress", grow_start), (b, "grow_progress", grow_end),
                        (a, "anim_spin_deg", 0.0), (b, "anim_spin_deg", self.spin_degrees),
                        (a, "anim_twist_factor", 1.0), (mid, "anim_twist_factor", 1.0 + self.twist_amount),
                        (b, "anim_twist_factor", 1.0)]

            for frame, path, value in keys:
                setattr(model, path, value)
                model.keyframe_insert(data_path=path, frame=frame)

            for idx, item in enumerate(model.per_strand_items):
                if self.preset in {"GROW_WEAVE", "STRAND_REVEAL"}:
                    initial = max(0.1, 1.0 - idx * self.stagger / max(1, model.strand_count))
                    item.length_scale = initial
                    item.keyframe_insert(data_path="length_scale", frame=a)
                    item.length_scale = 1.0
                    item.keyframe_insert(data_path="length_scale", frame=b)
                elif self.preset == "PULSE":
                    item.length_scale = 0.85
                    item.keyframe_insert(data_path="length_scale", frame=a)
                    item.length_scale = 1.0
                    item.keyframe_insert(data_path="length_scale", frame=mid)
                    item.length_scale = 0.85
                    item.keyframe_insert(data_path="length_scale", frame=b)
                else:
                    # 其余预设也清除旧动画遗留的单股缩放，统一从正常比例开始。
                    item.length_scale = 1.0
                    item.keyframe_insert(data_path="length_scale", frame=a)
                    item.keyframe_insert(data_path="length_scale", frame=b)
        finally:
            _UPDATING_FLAG = False

        # 设置曲线插值，动画保留在场景 Action 中，可在 Graph Editor 修改。
        if scene.animation_data and scene.animation_data.action:
            prefix = _model_fcurve_prefix(model, root)
            for fc in iter_action_fcurves(scene.animation_data.action):
                if (fc.data_path or "").startswith(prefix):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "BEZIER"
                    fc.update()

        scene.frame_set(a)
        rebuild_model_strands(model, root)
        if model.matrix_enabled or has_existing_matrix_copies(model):
            rebuild_matrix_copies(model, root)
        if self.auto_bake:
            bpy.ops.rope5.bake_animation()
        self.report({"INFO"}, f"已生成可编辑动画预设：{self.preset}（{a}-{b}帧）")
        return {"FINISHED"}


def get_rope_bone_names(model):
    return [f"RopeBone_{i + 1:03d}" for i in range(model.bone_count)]


def apply_rope_bone_weights(obj, model, armature_obj):
    """按绳索纵向环索引分配归一化的相邻骨骼权重。"""
    if obj is None or obj.type != "MESH" or armature_obj is None or armature_obj.type != "ARMATURE":
        return 0
    # 以 Armature 中真实存在的骨骼为准，避免用户修改骨骼数量后
    # 尚未重建骨骼链时，产生没有对应骨骼的孤立顶点组。
    actual_bones = sorted(
        (bone.name for bone in armature_obj.data.bones if bone.name.startswith("RopeBone_"))
    )
    names = actual_bones or get_rope_bone_names(model)
    if not names or not obj.data or not obj.data.vertices:
        return 0

    # 只清理本插件管理的骨骼组，不触碰用户自建顶点组。
    groups = {}
    for name in names:
        group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
        groups[name] = group
    for old_group in list(obj.vertex_groups):
        if old_group.name.startswith("RopeBone_") and old_group.name not in names:
            obj.vertex_groups.remove(old_group)

    # 批量清除旧权重，避免旧实现中“顶点数 × 骨骼数”的重复 remove 调用。
    all_indices = list(range(len(obj.data.vertices)))
    for group in groups.values():
        try:
            group.remove(all_indices)
        except RuntimeError:
            pass

    ring_segments = max(1, int(model.ring_segments))
    path_samples = max(1, int(model.path_samples))
    ring_vertex_count = (path_samples + 1) * ring_segments
    bone_total = len(names)
    smoothing = max(0.0, min(1.0, float(getattr(model, "bone_weight_smoothing", 0.65))))
    assigned = 0

    for vertex in obj.data.vertices:
        # 网格由 path_samples + 1 个圆环构成，端盖中心点最后追加。
        if vertex.index >= ring_vertex_count:
            t = 0.0 if vertex.index == ring_vertex_count else 1.0
        else:
            ring_index = min(path_samples, vertex.index // ring_segments)
            t = ring_index / path_samples

        bone_pos = max(0.0, min(float(bone_total - 1), t * (bone_total - 1)))
        lo = int(math.floor(bone_pos))
        hi = min(bone_total - 1, lo + 1)
        blend = bone_pos - lo
        # smoothstep 让相邻骨骼过渡更自然；smoothing=0 时保持线性权重。
        smooth_blend = blend * blend * (3.0 - 2.0 * blend)
        blend = blend * (1.0 - smoothing) + smooth_blend * smoothing

        if lo == hi or blend <= 1e-6:
            groups[names[lo]].add([vertex.index], 1.0, "REPLACE")
        elif blend >= 1.0 - 1e-6:
            groups[names[hi]].add([vertex.index], 1.0, "REPLACE")
        else:
            w_lo = 1.0 - blend
            w_hi = blend
            total = w_lo + w_hi
            groups[names[lo]].add([vertex.index], w_lo / total, "REPLACE")
            groups[names[hi]].add([vertex.index], w_hi / total, "REPLACE")
        assigned += 1

    mod = obj.modifiers.get("Rope_Armature")
    if mod is None:
        mod = obj.modifiers.new("Rope_Armature", "ARMATURE")
    mod.object = armature_obj
    mod.use_vertex_groups = True
    mod.use_bone_envelopes = False
    return assigned


class ROPE5_OT_CreateBoneRig(bpy.types.Operator):
    """沿当前绳索路径创建骨骼链，并为各绳股分配平滑权重。"""
    bl_idname = "rope5.create_bone_rig"
    bl_label = "创建骨骼绑定"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None:
            return {"CANCELLED"}
        path_obj = get_or_create_path_curve(model)
        if path_obj is None:
            self.report({"ERROR"}, "当前模型没有可用路径曲线")
            return {"CANCELLED"}
        try:
            frames = sample_curve_frames_by_length(path_obj, max(48, model.bone_count * 4), max(0.01, model.rope_length * model.grow_progress), root_props=root)
            if len(frames) < 2:
                raise RuntimeError("路径采样点不足，无法生成骨骼链")
            old_arm = model.bone_rig_object
            if old_arm and old_arm.type == "ARMATURE":
                arm_obj = old_arm
                arm_data = arm_obj.data
                # 仅重建静态骨骼结构；已有动画动作会因骨骼名称保持一致而尽量保留。
            else:
                arm_data = bpy.data.armatures.new(f"{model.base_name}_RopeRig_Data")
                arm_obj = bpy.data.objects.new(f"{model.base_name}_RopeRig", arm_data)
                get_or_create_collection(f"{model.base_name}_Rig").objects.link(arm_obj)
            arm_obj.matrix_world = Matrix.Identity(4)
            arm_obj.show_in_front = True
            arm_obj.display_type = "WIRE"
            # 保存当前选择和活动对象，避免创建骨骼后污染用户的建模选择状态。
            previous_active = context.view_layer.objects.active
            previous_selected = list(context.selected_objects)
            previous_mode = context.mode
            try:
                if context.object and context.object.mode != "OBJECT":
                    bpy.ops.object.mode_set(mode="OBJECT")
                bpy.ops.object.select_all(action="DESELECT")
                arm_obj.select_set(True)
                context.view_layer.objects.active = arm_obj
                bpy.ops.object.mode_set(mode="EDIT")
                for eb in list(arm_data.edit_bones):
                    arm_data.edit_bones.remove(eb)
                bone_count = int(model.bone_count)
                positions = [frames[round(i * (len(frames) - 1) / bone_count)][0] for i in range(bone_count + 1)]
                for i in range(bone_count):
                    bone = arm_data.edit_bones.new(f"RopeBone_{i + 1:03d}")
                    bone.head = positions[i]
                    bone.tail = positions[i + 1]
                    if (bone.tail - bone.head).length < 1e-5:
                        bone.tail = bone.head + Vector((0, 0, 0.01))
                    if i > 0:
                        bone.parent = arm_data.edit_bones.get(f"RopeBone_{i:03d}")
                        bone.use_connect = False
                bpy.ops.object.mode_set(mode="OBJECT")
            finally:
                if context.object and context.object.mode != "OBJECT":
                    try:
                        bpy.ops.object.mode_set(mode="OBJECT")
                    except Exception:
                        pass
                bpy.ops.object.select_all(action="DESELECT")
                for selected in previous_selected:
                    if selected.name in bpy.data.objects:
                        selected.select_set(True)
                if previous_active and previous_active.name in bpy.data.objects:
                    context.view_layer.objects.active = previous_active
            model.bone_rig_object = arm_obj
            model.bone_rig_enabled = True
            for obj in ensure_strand_objects(model, get_or_create_collection(f"{model.base_name}_Strands")):
                apply_rope_bone_weights(obj, model, arm_obj)
            self.report({"INFO"}, f"已创建 {model.bone_count} 根骨骼，并完成绳股权重绑定")
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, f"骨骼绑定失败：{exc}")
            return {"CANCELLED"}


class ROPE5_OT_RebuildBoneWeights(bpy.types.Operator):
    """仅重新计算当前模型各绳股的骨骼顶点权重，不重建骨骼结构。"""
    bl_idname = "rope5.rebuild_bone_weights"
    bl_label = "重算骨骼权重"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None or not model.bone_rig_enabled:
            self.report({"WARNING"}, "当前模型尚未启用骨骼绑定")
            return {"CANCELLED"}
        arm_obj = model.bone_rig_object
        if arm_obj is None or arm_obj.type != "ARMATURE":
            self.report({"ERROR"}, "骨骼对象丢失，请先重建骨骼链")
            return {"CANCELLED"}
        try:
            strand_objects = ensure_strand_objects(model, get_or_create_collection(f"{model.base_name}_Strands"))
            total_vertices = 0
            for obj in strand_objects:
                total_vertices += apply_rope_bone_weights(obj, model, arm_obj)
            self.report({"INFO"}, f"骨骼权重已重新计算：{len(strand_objects)} 股绳索，{total_vertices} 个顶点")
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, f"权重重算失败：{exc}")
            return {"CANCELLED"}


class ROPE5_OT_RemoveBoneRig(bpy.types.Operator):
    bl_idname = "rope5.remove_bone_rig"
    bl_label = "解除骨骼绑定"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None or not model.bone_rig_enabled:
            self.report({"WARNING"}, "当前模型没有骨骼绑定")
            return {"CANCELLED"}
        arm_obj = model.bone_rig_object
        for obj in ensure_strand_objects(model, get_or_create_collection(f"{model.base_name}_Strands")):
            mod = obj.modifiers.get("Rope_Armature")
            if mod:
                obj.modifiers.remove(mod)
            for group in list(obj.vertex_groups):
                if group.name.startswith("RopeBone_"):
                    obj.vertex_groups.remove(group)
        model.bone_rig_enabled = False
        model.bone_rig_object = None
        if arm_obj and arm_obj.name in bpy.data.objects:
            data = arm_obj.data
            bpy.data.objects.remove(arm_obj, do_unlink=True)
            if data and data.users == 0:
                bpy.data.armatures.remove(data)
        self.report({"INFO"}, "已解除骨骼绑定")
        return {"FINISHED"}


def get_rope_control_bone_names(arm_obj):
    if arm_obj is None or arm_obj.type != "ARMATURE":
        return []
    return sorted(b.name for b in arm_obj.data.bones if b.name.startswith("Rope_CTRL_"))


def build_rope_control_rig(arm_obj, model, context):
    """Create non-deforming control bones and pose constraints for selected deform bones."""
    if arm_obj is None or arm_obj.type != "ARMATURE":
        raise RuntimeError("骨骼对象无效")
    deform_names = sorted(
        (b.name for b in arm_obj.data.bones if b.name.startswith("RopeBone_")),
        key=lambda n: int(n.rsplit("_", 1)[-1])
    )
    if len(deform_names) < 2:
        raise RuntimeError("没有可用的 RopeBone 骨骼，请先创建骨骼绑定")

    previous_active = context.view_layer.objects.active
    previous_selected = list(context.selected_objects)
    try:
        if context.object and context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.select_all(action="DESELECT")
        arm_obj.select_set(True)
        context.view_layer.objects.active = arm_obj
        bpy.ops.object.mode_set(mode="EDIT")
        edit_bones = arm_obj.data.edit_bones

        # Remove only controls generated by this tool.
        for eb in list(edit_bones):
            if eb.name.startswith("Rope_CTRL_"):
                edit_bones.remove(eb)
        bpy.ops.object.mode_set(mode="OBJECT")

        count = max(2, min(int(model.controller_count), len(deform_names)))
        indices = []
        for i in range(count):
            idx = round(i * (len(deform_names) - 1) / max(1, count - 1))
            if idx not in indices:
                indices.append(idx)
        if 0 not in indices:
            indices.insert(0, 0)
        if len(deform_names) - 1 not in indices:
            indices.append(len(deform_names) - 1)

        bpy.ops.object.mode_set(mode="EDIT")
        edit_bones = arm_obj.data.edit_bones
        for ci, deform_idx in enumerate(indices):
            source = edit_bones.get(deform_names[deform_idx])
            if source is None:
                continue
            if ci == 0:
                label = "Head"
            elif ci == len(indices) - 1:
                label = "Tail"
            else:
                label = f"Mid_{ci:02d}"
            ctrl = edit_bones.new(f"Rope_CTRL_{label}")
            direction = source.tail - source.head
            if direction.length < 1e-5:
                direction = Vector((0.0, 0.0, 0.1))
            ctrl.head = source.head.copy()
            ctrl.tail = source.head + direction.normalized() * max(direction.length * 0.65, 0.04)
            ctrl.use_deform = False
            ctrl.use_connect = False
            ctrl.parent = None
        bpy.ops.object.mode_set(mode="OBJECT")

        # Replace only constraints owned by this add-on on the mapped deform bones.
        for pb in arm_obj.pose.bones:
            for con in list(pb.constraints):
                if con.name.startswith("RopeStudio_CTRL_"):
                    pb.constraints.remove(con)
        for ci, deform_idx in enumerate(indices):
            deform_name = deform_names[deform_idx]
            pb = arm_obj.pose.bones.get(deform_name)
            ctrl_name = next((n for n in get_rope_control_bone_names(arm_obj)
                              if n.endswith(("Head" if ci == 0 else "Tail" if ci == len(indices)-1 else f"Mid_{ci:02d}"))), None)
            if pb is None or ctrl_name is None:
                continue
            loc = pb.constraints.new("COPY_LOCATION")
            loc.name = "RopeStudio_CTRL_Location"
            loc.target = arm_obj
            loc.subtarget = ctrl_name
            loc.owner_space = "POSE"
            loc.target_space = "POSE"
            rot = pb.constraints.new("COPY_ROTATION")
            rot.name = "RopeStudio_CTRL_Rotation"
            rot.target = arm_obj
            rot.subtarget = ctrl_name
            rot.owner_space = "POSE"
            rot.target_space = "POSE"
        arm_obj.data.show_names = True
        arm_obj.show_in_front = True
        return len(indices)
    finally:
        try:
            if context.object and context.object.mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
        except Exception:
            pass
        try:
            bpy.ops.object.select_all(action="DESELECT")
            for obj in previous_selected:
                if obj and obj.name in bpy.data.objects:
                    obj.select_set(True)
            if previous_active and previous_active.name in bpy.data.objects:
                context.view_layer.objects.active = previous_active
        except Exception:
            pass


class ROPE5_OT_CreateControlRig(bpy.types.Operator):
    """Create head, tail and intermediate controller bones for the current rope rig."""
    bl_idname = "rope5.create_control_rig"
    bl_label = "生成 / 更新控制器"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None or not model.bone_rig_enabled:
            self.report({"WARNING"}, "请先创建骨骼绑定")
            return {"CANCELLED"}
        arm_obj = model.bone_rig_object
        if arm_obj is None or arm_obj.type != "ARMATURE":
            self.report({"ERROR"}, "骨骼对象丢失，请先重建骨骼链")
            return {"CANCELLED"}
        try:
            count = build_rope_control_rig(arm_obj, model, context)
            self.report({"INFO"}, f"已生成 {count} 个控制器骨骼，可在姿态模式中选择并移动")
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, f"控制器生成失败：{exc}")
            return {"CANCELLED"}


class ROPE5_OT_RemoveControlRig(bpy.types.Operator):
    bl_idname = "rope5.remove_control_rig"
    bl_label = "移除控制器"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        arm_obj = model.bone_rig_object if model else None
        if arm_obj is None or arm_obj.type != "ARMATURE":
            self.report({"WARNING"}, "当前模型没有可用骨骼对象")
            return {"CANCELLED"}
        try:
            for pb in arm_obj.pose.bones:
                for con in list(pb.constraints):
                    if con.name.startswith("RopeStudio_CTRL_"):
                        pb.constraints.remove(con)
            previous_active = context.view_layer.objects.active
            previous_selected = list(context.selected_objects)
            if context.object and context.object.mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
            bpy.ops.object.select_all(action="DESELECT")
            arm_obj.select_set(True)
            context.view_layer.objects.active = arm_obj
            bpy.ops.object.mode_set(mode="EDIT")
            for eb in list(arm_obj.data.edit_bones):
                if eb.name.startswith("Rope_CTRL_"):
                    arm_obj.data.edit_bones.remove(eb)
            bpy.ops.object.mode_set(mode="OBJECT")
            bpy.ops.object.select_all(action="DESELECT")
            for obj in previous_selected:
                if obj and obj.name in bpy.data.objects:
                    obj.select_set(True)
            if previous_active and previous_active.name in bpy.data.objects:
                context.view_layer.objects.active = previous_active
            self.report({"INFO"}, "已移除控制器，原骨骼绑定和权重保持不变")
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, f"移除控制器失败：{exc}")
            return {"CANCELLED"}


class ROPE5_OT_CreateCurveRig(bpy.types.Operator):
    """复制当前路径作为独立控制曲线，并切换绳索到该曲线驱动"""
    bl_idname = "rope5.create_curve_rig"
    bl_label = "创建 / 更新曲线绑定"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None:
            return {"CANCELLED"}
        source = model.target_curve
        if source is None or source.type != "CURVE":
            self.report({"ERROR"}, "请先指定有效的目标曲线")
            return {"CANCELLED"}

        old_rig = model.rig_curve
        if old_rig is not None and old_rig.type == "CURVE":
            rig_obj = old_rig
            new_data = source.data.copy()
            old_data = rig_obj.data
            rig_obj.data = new_data
            if old_data and old_data.users == 0:
                bpy.data.curves.remove(old_data)
            rig_obj.matrix_world = source.matrix_world.copy()
        else:
            rig_data = source.data.copy()
            rig_data.name = f"{model.base_name}_RigPath_Data"
            rig_obj = bpy.data.objects.new(f"{model.base_name}_RigPath", rig_data)
            col = get_or_create_collection(f"{model.base_name}_Rig")
            col.objects.link(rig_obj)
            rig_obj.matrix_world = source.matrix_world.copy()
            rig_obj.display_type = "WIRE"
            rig_obj.show_in_front = True

        rig_obj["rope5_role"] = "curve_rig"
        rig_obj["rope5_model"] = model.base_name
        model.rig_source_curve = source
        model.rig_curve = rig_obj
        model.rig_enabled = True
        try:
            rebuild_model_strands(model, root)
            if model.matrix_enabled or has_existing_matrix_copies(model):
                rebuild_matrix_copies(model, root)
        except Exception as exc:
            self.report({"ERROR"}, f"曲线绑定创建失败：{exc}")
            return {"CANCELLED"}

        self.report({"INFO"}, f"已创建独立控制曲线：{rig_obj.name}")
        return {"FINISHED"}


class ROPE5_OT_RefreshCurveRig(bpy.types.Operator):
    bl_idname = "rope5.refresh_curve_rig"
    bl_label = "刷新曲线绑定"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None or not model.rig_enabled or model.rig_curve is None:
            self.report({"WARNING"}, "当前模型尚未创建曲线绑定")
            return {"CANCELLED"}
        try:
            rebuild_model_strands(model, root)
            if model.matrix_enabled or has_existing_matrix_copies(model):
                rebuild_matrix_copies(model, root)
            self.report({"INFO"}, "曲线绑定已刷新")
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}


class ROPE5_OT_RemoveCurveRig(bpy.types.Operator):
    bl_idname = "rope5.remove_curve_rig"
    bl_label = "解除曲线绑定"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None or not model.rig_enabled:
            self.report({"WARNING"}, "当前模型没有曲线绑定")
            return {"CANCELLED"}
        rig_obj = model.rig_curve
        model.rig_enabled = False
        model.rig_curve = None
        model.rig_source_curve = None
        if rig_obj is not None and rig_obj.name in bpy.data.objects:
            rig_data = rig_obj.data
            bpy.data.objects.remove(rig_obj, do_unlink=True)
            if rig_data and rig_data.users == 0:
                bpy.data.curves.remove(rig_data)
        try:
            rebuild_model_strands(model, root)
            if model.matrix_enabled or has_existing_matrix_copies(model):
                rebuild_matrix_copies(model, root)
        except Exception as exc:
            self.report({"ERROR"}, f"已解除绑定，但模型刷新失败：{exc}")
            return {"CANCELLED"}
        self.report({"INFO"}, "已解除曲线绑定，恢复使用原始目标曲线")
        return {"FINISHED"}


@persistent
def on_depsgraph_update_post(scene, depsgraph):
    """只记录绑定曲线更新；由安静窗口判断交互是否结束，绝不查询 active_operator。"""
    global _CURVE_REFRESH_TIMER_ACTIVE, _CURVE_REFRESH_LAST_CHANGE

    # 网格重建本身也会产生 depsgraph 更新，必须忽略，避免刷新任务自我触发。
    if _UPDATING_FLAG:
        return

    try:
        changed_names = set()
        for update in depsgraph.updates:
            datablock = update.id
            original = getattr(datablock, "original", None)
            for candidate in (datablock, original):
                if candidate is None:
                    continue
                name = getattr(candidate, "name_full", None) or getattr(candidate, "name", None)
                if name:
                    changed_names.add(name)
    except Exception:
        return

    if not changed_names:
        return

    found = False
    for scn in bpy.data.scenes:
        root = getattr(scn, PROP_GROUP_NAME, None)
        if root is None:
            continue
        for model in root.models:
            if not getattr(model, "rig_enabled", False):
                continue
            curve = getattr(model, "rig_curve", None)
            if curve is None or curve.type != "CURVE":
                continue
            curve_data = curve.data
            object_name = getattr(curve, "name_full", curve.name)
            data_name = getattr(curve_data, "name_full", curve_data.name) if curve_data else None
            if object_name in changed_names or (data_name and data_name in changed_names):
                _CURVE_REFRESH_PENDING.add((scn.name, model.base_name, curve.name))
                found = True

    if not found:
        return

    # 每次曲线更新都重置安静窗口。拖动期间持续延期，松开鼠标后只刷新一次。
    _CURVE_REFRESH_LAST_CHANGE = time.monotonic()
    if not _CURVE_REFRESH_TIMER_ACTIVE:
        _CURVE_REFRESH_TIMER_ACTIVE = True
        try:
            bpy.app.timers.register(
                _flush_curve_rig_refresh,
                first_interval=_CURVE_REFRESH_TIMER_INTERVAL,
                persistent=True,
            )
        except TypeError:
            try:
                bpy.app.timers.register(
                    _flush_curve_rig_refresh,
                    first_interval=_CURVE_REFRESH_TIMER_INTERVAL,
                )
            except Exception:
                _CURVE_REFRESH_TIMER_ACTIVE = False
        except Exception:
            _CURVE_REFRESH_TIMER_ACTIVE = False


def _flush_curve_rig_refresh():
    """曲线停止变化一小段时间后刷新；任何异常都必须释放锁和定时器状态。"""
    global _CURVE_REFRESH_TIMER_ACTIVE, _CURVE_REFRESH_LAST_CHANGE, _UPDATING_FLAG

    # 不使用 bpy.context.active_operator 判断模态状态：Blender 可能保留上一次
    # TRANSFORM 操作作为 active_operator，导致刷新定时器永远延期、后续刷新失效。
    elapsed = time.monotonic() - _CURVE_REFRESH_LAST_CHANGE
    if elapsed < _CURVE_REFRESH_QUIET_PERIOD:
        return max(0.05, min(_CURVE_REFRESH_TIMER_INTERVAL, _CURVE_REFRESH_QUIET_PERIOD - elapsed))

    if not _CURVE_REFRESH_PENDING:
        _CURVE_REFRESH_TIMER_ACTIVE = False
        return None

    if _UPDATING_FLAG:
        return _CURVE_REFRESH_TIMER_INTERVAL

    pending = set(_CURVE_REFRESH_PENDING)
    _CURVE_REFRESH_PENDING.clear()
    _UPDATING_FLAG = True
    try:
        for scene_name, model_name, curve_name in pending:
            scene = bpy.data.scenes.get(scene_name)
            if scene is None:
                continue
            root = getattr(scene, PROP_GROUP_NAME, None)
            if root is None:
                continue
            for model in root.models:
                curve = getattr(model, "rig_curve", None)
                if (model.base_name != model_name or not model.rig_enabled or curve is None
                        or curve.type != "CURVE" or curve.name != curve_name):
                    continue
                try:
                    rebuild_model_strands(model, root)
                    if model.matrix_enabled or has_existing_matrix_copies(model):
                        rebuild_matrix_copies(model, root)
                except Exception as exc:
                    print(f"[RopeStudio Curve Rig] 自动刷新模型 {model_name} 失败：{exc}")
                break
    except Exception as exc:
        print(f"[RopeStudio Curve Rig] 自动刷新任务异常：{exc}")
    finally:
        _UPDATING_FLAG = False

    # 如果刷新期间又收到真正的曲线更新，继续等待新的安静窗口。
    if _CURVE_REFRESH_PENDING:
        return _CURVE_REFRESH_TIMER_INTERVAL
    _CURVE_REFRESH_TIMER_ACTIVE = False
    return None


class ROPE5_OT_FitCurveLength(bpy.types.Operator):
    bl_idname = "rope5.fit_curve_length"
    bl_label = "Fit Curve Length"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return {"CANCELLED"}
        curve_obj = get_or_create_path_curve(model)
        total_len = get_curve_total_length(curve_obj)
        if total_len <= 1e-5:
            self.report({"WARNING"}, tr("warn_curve_short", root_props))
            return {"CANCELLED"}
        model.rope_length = min(1000.0, total_len)
        self.report({"INFO"}, tr("info_fit", root_props, val=model.rope_length))
        return {"FINISHED"}


class ROPE5_OT_RefreshStrands(bpy.types.Operator):
    bl_idname = "rope5.refresh_strands"
    bl_label = "Build / Refresh Strands"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        if root_props is None:
            self.report({"ERROR"}, tr("err_no_props", None))
            return {"CANCELLED"}
        ensure_default_model_exists(root_props)
        model = get_active_model(root_props)
        try:
            objs = rebuild_model_strands(model, root_props)
            if model.matrix_enabled or has_existing_matrix_copies(model):
                rebuild_matrix_copies(model, root_props)
            self.report({"INFO"}, tr("info_refresh", root_props, count=len(objs)))
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}


class ROPE5_OT_BakeAnimation(bpy.types.Operator):
    bl_idname = "rope5.bake_animation"
    bl_label = "Bake Animation"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        global _UPDATING_FLAG
        scene = context.scene
        root_props = getattr(scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            self.report({"ERROR"}, tr("err_no_props", None))
            return {"CANCELLED"}

        start_f = scene.frame_start
        end_f = scene.frame_end
        if end_f <= start_f:
            self.report({"ERROR"}, tr("err_frame_range", root_props))
            return {"CANCELLED"}

        prev_realtime = root_props.realtime_preview
        _UPDATING_FLAG = True
        try:
            root_props.realtime_preview = False
            sync_per_strand_items(model)
            col = get_or_create_collection(f"{model.base_name}_Strands")
            path_obj = get_or_create_path_curve(model)
            strand_objs = ensure_strand_objects(model, col)

            frame_list = list(range(start_f, end_f + 1))

            scene.frame_set(start_f)
            base_len_0 = max(0.01, model.rope_length * model.grow_progress)
            twists_0 = model.twists_per_meter * model.anim_twist_factor
            spin_0 = math.radians(model.anim_spin_deg)

            for s_idx, obj in enumerate(strand_objs):
                obj.animation_data_clear()
                if obj.data.shape_keys is not None:
                    obj.shape_key_clear()

                item = model.per_strand_items[s_idx]
                frames_0 = sample_curve_frames_by_length(
                    path_obj,
                    model.path_samples,
                    max(0.01, base_len_0 * item.length_scale),
                    root_props=root_props,
                )
                init_mesh = build_single_strand_mesh_data(
                    mesh_name=f"{obj.name}_BakedMesh",
                    force_caps=True,
                    frames=frames_0,
                    strand_idx=s_idx,
                    strand_count=model.strand_count,
                    helix_radius=model.helix_radius * item.helix_scale,
                    strand_radius=model.strand_radius * item.radius_scale,
                    effective_twists_per_meter=twists_0,
                    extra_spin_angle=spin_0,
                    phase_offset_rad=math.radians(item.phase_offset_deg),
                    path_samples=model.path_samples,
                    ring_segments=model.ring_segments,
                    align_closed_loop=model.align_closed_loop,
                    cap_ends=model.cap_ends,
                )
                old_mesh = obj.data
                prev_mats = [m for m in old_mesh.materials if m is not None] if old_mesh else []
                obj.data = init_mesh
                for m in prev_mats:
                    obj.data.materials.append(m)
                if old_mesh and old_mesh.users == 0:
                    bpy.data.meshes.remove(old_mesh)
                obj["rope5_baked"] = True

                obj.shape_key_add(name="Basis", from_mix=False)
                obj.data.shape_keys.use_relative = True

            for f in frame_list:
                scene.frame_set(f)
                cur_base_len = max(0.01, model.rope_length * model.grow_progress)
                cur_twists = model.twists_per_meter * model.anim_twist_factor
                cur_spin = math.radians(model.anim_spin_deg)

                for s_idx, obj in enumerate(strand_objs):
                    item = model.per_strand_items[s_idx]
                    cur_frames = sample_curve_frames_by_length(
                        path_obj,
                        model.path_samples,
                        max(0.01, cur_base_len * item.length_scale),
                        root_props=root_props,
                    )
                    step_mesh = build_single_strand_mesh_data(
                        mesh_name="tmp_bake_mesh",
                        force_caps=True,
                        frames=cur_frames,
                        strand_idx=s_idx,
                        strand_count=model.strand_count,
                        helix_radius=model.helix_radius * item.helix_scale,
                        strand_radius=model.strand_radius * item.radius_scale,
                        effective_twists_per_meter=cur_twists,
                        extra_spin_angle=cur_spin,
                        phase_offset_rad=math.radians(item.phase_offset_deg),
                        path_samples=model.path_samples,
                        ring_segments=model.ring_segments,
                        align_closed_loop=model.align_closed_loop,
                        cap_ends=model.cap_ends,
                    )

                    sk = obj.shape_key_add(name=f"F_{f}", from_mix=False)
                    for v_i, v in enumerate(step_mesh.vertices):
                        sk.data[v_i].co = v.co
                    bpy.data.meshes.remove(step_mesh)


            # 每个 F_n 形态键只在 n-1 / n / n+1 帧打 0 / 1 / 0；
            # 之前每键从自己的帧才开始打点，起始帧之前会被常量外插成 1，造成所有帧叠加
            for obj in strand_objs:
                keys = obj.data.shape_keys
                if keys is None:
                    continue
                for kb in keys.key_blocks:
                    if not kb.name.startswith("F_"):
                        continue
                    kf = int(kb.name[2:])
                    for ff, val in ((kf - 1, 0.0), (kf, 1.0), (kf + 1, 0.0)):
                        if start_f <= ff <= end_f:
                            kb.value = val
                            kb.keyframe_insert(data_path="value", frame=ff)
                if keys.animation_data and keys.animation_data.action:
                    for fc in iter_action_fcurves(keys.animation_data.action):
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"

            scene.frame_set(start_f)
            self.report({"INFO"}, tr("info_bake", root_props, start=start_f, end=end_f))
            return {"FINISHED"}
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        finally:
            root_props.realtime_preview = prev_realtime
            _UPDATING_FLAG = False


def draw_prop_with_key(
    layout,
    data_obj,
    prop_name: str,
    root_props,
    label_key: str,
    strand_index: int = -1,
    matrix_item_index: int = -1,
):
    row = layout.row(align=True)
    row.prop(data_obj, prop_name, text=tr(label_key, root_props))
    op = row.operator(ROPE5_OT_KeySingleProp.bl_idname, text="", icon="KEY_HLT")
    op.target_path = prop_name
    op.strand_index = strand_index
    op.matrix_item_index = matrix_item_index



def on_material_prop_realtime_update(model: RopeModelSettings, context):
    if has_existing_strands(model) or has_existing_matrix_copies(model):
        apply_material_to_model(model)


def on_material_preset_change(model: RopeModelSettings, context):
    preset = model.material_preset
    if preset == "HEMP_ROPE":
        model.material_color = (0.68, 0.52, 0.34, 1.0)
        model.material_roughness = 0.78
        model.material_metallic = 0.0
        model.material_emission_strength = 0.0
    elif preset == "GOLD_WIRE":
        model.material_color = (0.95, 0.74, 0.28, 1.0)
        model.material_roughness = 0.24
        model.material_metallic = 1.0
        model.material_emission_strength = 0.0
    elif preset == "STEEL_CABLE":
        model.material_color = (0.72, 0.75, 0.78, 1.0)
        model.material_roughness = 0.32
        model.material_metallic = 1.0
        model.material_emission_strength = 0.0
    elif preset == "SILK_SATIN":
        model.material_color = (0.85, 0.22, 0.28, 1.0)
        model.material_roughness = 0.28
        model.material_metallic = 0.1
        model.material_emission_strength = 0.0
    elif preset == "NEON_GLOW":
        model.material_color = (0.12, 0.85, 1.0, 1.0)
        model.material_roughness = 0.2
        model.material_metallic = 0.0
        model.material_emission_strength = 4.5


def build_or_update_principled_material(
    mat_name: str,
    rgba,
    roughness: float,
    metallic: float,
    emission_strength: float,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = None
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            bsdf = node
            break
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new(type="ShaderNodeBsdfPrincipled")
        out = nt.nodes.new(type="ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = tuple(rgba)
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = tuple(rgba)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = (
            rgba[0] * emission_strength,
            rgba[1] * emission_strength,
            rgba[2] * emission_strength,
            1.0,
        )
    return mat


def shift_rgba_hue(rgba, hue_shift: float):
    import colorsys
    r, g, b, a = rgba[0], rgba[1], rgba[2], rgba[3]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.15:
        s = 0.55
    h = (h + hue_shift) % 1.0
    nr, ng, nb = colorsys.hsv_to_rgb(h, s, v)
    return (nr, ng, nb, a)


def apply_material_to_model(model: RopeModelSettings) -> int:
    strand_prefix = f"{model.base_name}_Strand_"
    mat_prefix = f"{model.base_name}_Mat_"
    strand_objs = sorted(
        [obj for obj in bpy.data.objects if obj.name.startswith(strand_prefix) and obj.type == "MESH"],
        key=lambda o: o.name,
    )
    matrix_objs = sorted(
        [obj for obj in bpy.data.objects if obj.name.startswith(mat_prefix) and obj.type == "MESH"],
        key=lambda o: o.name,
    )

    if model.assigned_material is not None:
        target_mat = model.assigned_material
        for obj in strand_objs + matrix_objs:
            obj.data.materials.clear()
            obj.data.materials.append(target_mat)
        return len(strand_objs) + len(matrix_objs)

    base_mat = build_or_update_principled_material(
        mat_name=f"{model.base_name}_Material",
        rgba=model.material_color,
        roughness=model.material_roughness,
        metallic=model.material_metallic,
        emission_strength=model.material_emission_strength,
    )

    count = max(1, len(strand_objs))
    for idx, obj in enumerate(strand_objs):
        obj.data.materials.clear()
        if model.material_per_strand_tint and count > 1:
            tinted_rgba = shift_rgba_hue(model.material_color, idx / count)
            s_mat = build_or_update_principled_material(
                mat_name=f"{model.base_name}_StrandMat_{idx + 1:02d}",
                rgba=tinted_rgba,
                roughness=model.material_roughness,
                metallic=model.material_metallic,
                emission_strength=model.material_emission_strength,
            )
            obj.data.materials.append(s_mat)
        else:
            obj.data.materials.append(base_mat)

    for idx, obj in enumerate(matrix_objs):
        obj.data.materials.clear()
        if model.material_per_strand_tint and len(strand_objs) > 1:
            tinted_rgba = shift_rgba_hue(model.material_color, idx % len(strand_objs) / len(strand_objs))
            s_mat = build_or_update_principled_material(
                mat_name=f"{model.base_name}_StrandMat_{(idx % len(strand_objs)) + 1:02d}",
                rgba=tinted_rgba,
                roughness=model.material_roughness,
                metallic=model.material_metallic,
                emission_strength=model.material_emission_strength,
            )
            obj.data.materials.append(s_mat)
        else:
            obj.data.materials.append(base_mat)

    sync_materials_to_matrix_objects(model, matrix_objs)
    return len(strand_objs) + len(matrix_objs)


def clear_material_from_model(model: RopeModelSettings):
    strand_prefix = f"{model.base_name}_Strand_"
    mat_prefix = f"{model.base_name}_Mat_"
    for obj in bpy.data.objects:
        if obj.type == "MESH" and (obj.name.startswith(strand_prefix) or obj.name.startswith(mat_prefix)):
            obj.data.materials.clear()


class ROPE5_OT_ApplyMaterial(bpy.types.Operator):
    """一键为当前绳索模型及矩阵副本应用材质"""

    bl_idname = "rope5.apply_material"
    bl_label = "One-Click Apply Material"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return {"CANCELLED"}
        if not has_existing_strands(model):
            rebuild_model_strands(model, root_props)
        cnt = apply_material_to_model(model)
        self.report({"INFO"}, tr("info_mat_applied", root_props, name=model.base_name, count=cnt))
        return {"FINISHED"}


class ROPE5_OT_ClearMaterial(bpy.types.Operator):
    """清除当前绳索模型及矩阵副本的材质槽"""

    bl_idname = "rope5.clear_material"
    bl_label = "Clear Materials"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return {"CANCELLED"}
        clear_material_from_model(model)
        self.report({"INFO"}, tr("info_mat_cleared", root_props, name=model.base_name))
        return {"FINISHED"}


class ROPE5_OT_MaterialPopup(bpy.types.Operator):
    """打开独立的绳索材质设置弹窗"""

    bl_idname = "rope5.material_popup"
    bl_label = "Rope Material Studio"
    bl_options = {"REGISTER", "UNDO"}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=360)

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return
        layout.prop(model, "assigned_material", text=tr("mat_slot_picker", root_props))
        if model.assigned_material is None:
            layout.prop(model, "material_preset", text=tr("mat_preset", root_props))
            draw_prop_with_key(layout, model, "material_color", root_props, "mat_base_color")
            draw_prop_with_key(layout, model, "material_roughness", root_props, "mat_roughness")
            draw_prop_with_key(layout, model, "material_metallic", root_props, "mat_metallic")
            draw_prop_with_key(layout, model, "material_emission_strength", root_props, "mat_emission_strength")
            draw_prop_with_key(layout, model, "material_per_strand_tint", root_props, "mat_per_strand_tint")

    def execute(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return {"CANCELLED"}
        if not has_existing_strands(model):
            rebuild_model_strands(model, root_props)
        cnt = apply_material_to_model(model)
        self.report({"INFO"}, tr("info_mat_applied", root_props, name=model.base_name, count=cnt))
        return {"FINISHED"}


class ROPE5_PT_MainHeaderPanel(bpy.types.Panel):
    bl_label = ""
    bl_idname = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY

    def draw_header(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        self.layout.label(text=tr("panel_main", root_props))

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        if root_props is None:
            layout.label(text=tr("props_missing", None))
            return

        row_lang = layout.row()
        row_lang.scale_y = 1.2
        row_lang.operator(ROPE5_OT_ToggleLang.bl_idname, text=tr("lang_btn", root_props), icon="WORLD")

        layout.prop(root_props, "realtime_preview", text=tr("realtime_preview", root_props))

        box_models = layout.box()
        box_models.label(text=tr("panel_models", root_props), icon="OUTLINER_OB_CURVE")
        box_models.template_list(
            "ROPE5_UL_ModelList",
            "",
            root_props,
            "models",
            root_props,
            "active_model_index",
            rows=3,
        )
        row_m_btns = box_models.row(align=True)
        row_m_btns.scale_y = 1.2
        row_m_btns.operator(ROPE5_OT_CreateNewModel.bl_idname, text=tr("new_model_instance", root_props), icon="ADD")
        row_m_btns.operator(ROPE5_OT_DeleteActiveModel.bl_idname, text=tr("del_model_instance", root_props), icon="TRASH")

        model = get_active_model(root_props)
        if model is None:
            return

        col = layout.column(align=True)
        col.prop(model, "base_name", text=tr("base_name", root_props))
        col.prop(model, "target_curve", text=tr("target_curve", root_props))
        row_opts = col.row(align=True)
        row_opts.prop(model, "align_closed_loop", text=tr("align_closed_loop", root_props))
        op_k1 = row_opts.operator(ROPE5_OT_KeySingleProp.bl_idname, text="", icon="KEY_HLT")
        op_k1.target_path = "align_closed_loop"
        row_opts.prop(model, "cap_ends", text=tr("cap_ends", root_props))
        op_k2 = row_opts.operator(ROPE5_OT_KeySingleProp.bl_idname, text="", icon="KEY_HLT")
        op_k2.target_path = "cap_ends"

        row_fit = layout.row(align=True)
        row_fit.operator(ROPE5_OT_FitCurveLength.bl_idname, text=tr("fit_curve_len", root_props), icon="DRIVER_DISTANCE")
        row_fit.operator(ROPE5_OT_RefreshStrands.bl_idname, text=tr("refresh_strands", root_props), icon="FILE_REFRESH")

        row_mat_quick = layout.row(align=True)
        row_mat_quick.operator(ROPE5_OT_ApplyMaterial.bl_idname, text=tr("mat_apply_btn", root_props), icon="MATERIAL")
        row_mat_quick.operator(ROPE5_OT_MaterialPopup.bl_idname, text=tr("mat_popup_btn", root_props), icon="WINDOW")


class ROPE5_PT_CurveRigSubPanel(bpy.types.Panel):
    bl_label = "曲线绑定系统"
    bl_idname = "ROPE5_PT_curve_rig"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = self.layout
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None:
            return
        layout.label(text=("绑定状态：已启用" if model.rig_enabled else "绑定状态：未启用"),
                     icon=("CHECKMARK" if model.rig_enabled else "RADIOBUT_OFF"))
        if model.rig_enabled:
            layout.prop(model, "rig_curve", text="控制曲线")
            layout.prop(model, "rig_lock_topology", text="绑定期间锁定拓扑")
            row = layout.row(align=True)
            row.operator(ROPE5_OT_RefreshCurveRig.bl_idname, text="刷新绑定", icon="FILE_REFRESH")
            row.operator(ROPE5_OT_RemoveCurveRig.bl_idname, text="解除绑定", icon="UNLINKED")
        else:
            layout.operator(ROPE5_OT_CreateCurveRig.bl_idname, text="创建独立控制曲线", icon="CONSTRAINT")


class ROPE5_PT_BoneRigSubPanel(bpy.types.Panel):
    bl_label = "骨骼绑定与控制器"
    bl_idname = "ROPE5_PT_bone_rig"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = self.layout
        root = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root)
        if model is None:
            return
        layout.label(text="骨骼绑定系统 v1.9.7", icon="ARMATURE_DATA")
        layout.prop(model, "bone_count", text="骨骼数量")
        layout.prop(model, "bone_weight_smoothing", text="权重平滑")
        if model.bone_rig_enabled:
            layout.label(text=(f"骨骼绑定：{model.bone_rig_object.name if model.bone_rig_object else '对象丢失'}"), icon="CHECKMARK")
            row = layout.row(align=True)
            row.operator(ROPE5_OT_CreateBoneRig.bl_idname, text="重建骨骼链", icon="FILE_REFRESH")
            row.operator(ROPE5_OT_RemoveBoneRig.bl_idname, text="解除绑定", icon="UNLINKED")
            layout.operator(ROPE5_OT_RebuildBoneWeights.bl_idname, text="重新计算骨骼权重", icon="MOD_VERTEX_WEIGHT")
            layout.separator()
            layout.label(text="控制器管理", icon="EMPTY_AXIS")
            layout.prop(model, "controller_count", text="控制器数量")
            row_ctrl = layout.row(align=True)
            row_ctrl.operator(ROPE5_OT_CreateControlRig.bl_idname, text="生成 / 更新控制器", icon="BONE_DATA")
            row_ctrl.operator(ROPE5_OT_RemoveControlRig.bl_idname, text="移除控制器", icon="X")
            layout.label(text="在姿态模式中选择 Rope_CTRL 骨骼进行控制。", icon="INFO")
        else:
            layout.operator(ROPE5_OT_CreateBoneRig.bl_idname, text="创建骨骼绑定", icon="BONE_DATA")


class ROPE5_PT_GlobalParamsSubPanel(bpy.types.Panel):
    bl_label = ""
    bl_idname = "ROPE5_PT_global_params"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        self.layout.label(text=tr("panel_global", root_props))

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return

        draw_prop_with_key(layout, model, "rope_length", root_props, "rope_length")
        draw_prop_with_key(layout, model, "helix_radius", root_props, "helix_radius")
        draw_prop_with_key(layout, model, "strand_radius", root_props, "strand_radius")
        draw_prop_with_key(layout, model, "twists_per_meter", root_props, "twists_per_meter")
        draw_prop_with_key(layout, model, "grow_progress", root_props, "grow_progress")
        draw_prop_with_key(layout, model, "anim_twist_factor", root_props, "anim_twist_factor")
        draw_prop_with_key(layout, model, "anim_spin_deg", root_props, "anim_spin_deg")
        topology_col = layout.column()
        topology_col.enabled = not (model.rig_enabled and model.rig_lock_topology)
        draw_prop_with_key(topology_col, model, "path_samples", root_props, "path_samples")
        draw_prop_with_key(topology_col, model, "ring_segments", root_props, "ring_segments")
        draw_prop_with_key(layout, model, "add_subsurf", root_props, "add_subsurf")
        if model.add_subsurf:
            draw_prop_with_key(layout, model, "subsurf_levels", root_props, "subsurf_levels")


class ROPE5_PT_PerStrandSubPanel(bpy.types.Panel):
    bl_label = ""
    bl_idname = "ROPE5_PT_per_strand"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        self.layout.label(text=tr("panel_strand", root_props))

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return

        topology_col = layout.column()
        topology_col.enabled = not (model.rig_enabled and model.rig_lock_topology)
        draw_prop_with_key(topology_col, model, "strand_count", root_props, "strand_count")

        display_count = min(model.strand_count, len(model.per_strand_items))
        if display_count < model.strand_count:
            layout.operator(ROPE5_OT_RefreshStrands.bl_idname, text=tr("refresh_strands", root_props), icon="FILE_REFRESH")

        for idx in range(display_count):
            item = model.per_strand_items[idx]
            box = layout.box()
            header = box.row(align=True)
            title_txt = tr("strand_item_fmt", root_props, idx=idx + 1, prefix=model.base_name)
            header.prop(
                item,
                "expanded",
                text=title_txt,
                icon="TRIA_DOWN" if item.expanded else "TRIA_RIGHT",
                emboss=False,
            )
            if item.expanded:
                draw_prop_with_key(box, item, "length_scale", root_props, "length_scale", strand_index=idx)
                draw_prop_with_key(box, item, "radius_scale", root_props, "radius_scale", strand_index=idx)
                draw_prop_with_key(box, item, "helix_scale", root_props, "helix_scale", strand_index=idx)
                draw_prop_with_key(box, item, "phase_offset_deg", root_props, "phase_offset_deg", strand_index=idx)


class ROPE5_PT_MatrixSubPanel(bpy.types.Panel):
    bl_label = ""
    bl_idname = "ROPE5_PT_matrix_array"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        self.layout.label(text=tr("panel_matrix", root_props))

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return

        draw_prop_with_key(layout, model, "matrix_enabled", root_props, "matrix_enable")

        grid_box = layout.box()
        row_xyz = grid_box.row(align=True)
        row_xyz.prop(model, "matrix_count_x", text=tr("matrix_count_x", root_props))
        op_kx = row_xyz.operator(ROPE5_OT_KeySingleProp.bl_idname, text="", icon="KEY_HLT")
        op_kx.target_path = "matrix_count_x"
        row_xyz.prop(model, "matrix_count_y", text=tr("matrix_count_y", root_props))
        op_ky = row_xyz.operator(ROPE5_OT_KeySingleProp.bl_idname, text="", icon="KEY_HLT")
        op_ky.target_path = "matrix_count_y"
        row_xyz.prop(model, "matrix_count_z", text=tr("matrix_count_z", root_props))
        op_kz = row_xyz.operator(ROPE5_OT_KeySingleProp.bl_idname, text="", icon="KEY_HLT")
        op_kz.target_path = "matrix_count_z"

        draw_prop_with_key(grid_box, model, "matrix_step", root_props, "matrix_step")
        draw_prop_with_key(grid_box, model, "matrix_center", root_props, "matrix_center")

        col_steps = grid_box.column(align=True)
        draw_prop_with_key(col_steps, model, "matrix_rot_step_deg", root_props, "matrix_rot_step_deg")
        draw_prop_with_key(col_steps, model, "matrix_scale_step", root_props, "matrix_scale_step")
        draw_prop_with_key(col_steps, model, "matrix_twist_step", root_props, "matrix_twist_step")
        draw_prop_with_key(col_steps, model, "matrix_phase_step_deg", root_props, "matrix_phase_step_deg")
        draw_prop_with_key(col_steps, model, "matrix_grow_step", root_props, "matrix_grow_step")

        row_m_ops = layout.row(align=True)
        row_m_ops.scale_y = 1.2
        row_m_ops.operator(ROPE5_OT_GenerateMatrix.bl_idname, text=tr("matrix_generate", root_props), icon="MOD_ARRAY")
        row_m_ops.operator(ROPE5_OT_ClearMatrix.bl_idname, text=tr("matrix_clear", root_props), icon="X")

        # 逐项单独调整区
        item_box = layout.box()
        item_box.label(text=tr("matrix_list_title", root_props), icon="OBJECT_DATA")
        item_box.template_list(
            "ROPE5_UL_MatrixList",
            "",
            model,
            "matrix_items",
            model,
            "active_matrix_index",
            rows=4,
        )

        if len(model.matrix_items) > 0:
            idx = max(0, min(model.active_matrix_index, len(model.matrix_items) - 1))
            m_item = model.matrix_items[idx]

            sub = item_box.column(align=True)
            draw_prop_with_key(sub, m_item, "enabled", root_props, "matrix_item_active", matrix_item_index=idx)
            draw_prop_with_key(sub, m_item, "custom_pos", root_props, "matrix_item_pos", matrix_item_index=idx)
            draw_prop_with_key(sub, m_item, "custom_rot_deg", root_props, "matrix_item_rot", matrix_item_index=idx)
            draw_prop_with_key(sub, m_item, "custom_scale", root_props, "matrix_item_scale", matrix_item_index=idx)
            draw_prop_with_key(sub, m_item, "custom_twist_offset", root_props, "matrix_item_twist", matrix_item_index=idx)
            draw_prop_with_key(sub, m_item, "custom_phase_offset_deg", root_props, "matrix_item_phase", matrix_item_index=idx)
            draw_prop_with_key(sub, m_item, "custom_grow_offset", root_props, "matrix_item_grow", matrix_item_index=idx)

            row_act = item_box.row(align=True)
            row_act.operator(ROPE5_OT_ResetMatrixItem.bl_idname, text=tr("matrix_item_reset", root_props), icon="LOOP_BACK")
            row_act.operator(ROPE5_OT_RemoveMatrixItem.bl_idname, text=tr("matrix_item_remove", root_props), icon="TRASH")


class ROPE5_PT_MaterialSubPanel(bpy.types.Panel):
    bl_label = ""
    bl_idname = "ROPE5_PT_material_setup"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        self.layout.label(text=tr("panel_material", root_props))

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        model = get_active_model(root_props)
        if model is None:
            return

        layout.prop(model, "assigned_material", text=tr("mat_slot_picker", root_props))
        if model.assigned_material is None:
            layout.prop(model, "material_preset", text=tr("mat_preset", root_props))
            draw_prop_with_key(layout, model, "material_color", root_props, "mat_base_color")
            draw_prop_with_key(layout, model, "material_roughness", root_props, "mat_roughness")
            draw_prop_with_key(layout, model, "material_metallic", root_props, "mat_metallic")
            draw_prop_with_key(layout, model, "material_emission_strength", root_props, "mat_emission_strength")
            draw_prop_with_key(layout, model, "material_per_strand_tint", root_props, "mat_per_strand_tint")

        row_btns = layout.row(align=True)
        row_btns.scale_y = 1.2
        row_btns.operator(ROPE5_OT_ApplyMaterial.bl_idname, text=tr("mat_apply_btn", root_props), icon="MATERIAL")
        row_btns.operator(ROPE5_OT_ClearMaterial.bl_idname, text=tr("mat_clear_btn", root_props), icon="X")

        row_pop = layout.row()
        row_pop.operator(ROPE5_OT_MaterialPopup.bl_idname, text=tr("mat_popup_btn", root_props), icon="WINDOW")


class ROPE5_PT_BakeSubPanel(bpy.types.Panel):
    bl_label = ""
    bl_idname = "ROPE5_PT_bake_anim"
    bl_parent_id = "ROPE5_PT_main_header"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = PANEL_CATEGORY
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        self.layout.label(text=tr("panel_bake_v17", root_props))

    def draw(self, context):
        layout = self.layout
        root_props = getattr(context.scene, PROP_GROUP_NAME, None)
        layout.label(text="动画预设库（可编辑关键帧）", icon="ACTION")
        row_preset = layout.row()
        row_preset.scale_y = 1.35
        row_preset.operator(ROPE5_OT_AnimationPreset.bl_idname, text="选择 / 应用动画预设", icon="PLAY")
        row_weave = layout.row()
        row_weave.scale_y = 1.15
        row_weave.operator(ROPE5_OT_GenerateWeavingAnim.bl_idname, text=tr("weave_anim_btn", root_props), icon="MOD_WAVE")
        row = layout.row()
        row.scale_y = 1.5
        row.operator(ROPE5_OT_BakeAnimation.bl_idname, text=tr("bake_anim", root_props), icon="RENDER_ANIMATION")


CLASSES = (
    PerStrandItem,
    MatrixCopyItem,
    RopeModelSettings,
    RopeStudio5XProps,
    ROPE5_UL_ModelList,
    ROPE5_UL_MatrixList,
    ROPE5_OT_GenerateMatrix,
    ROPE5_OT_ClearMatrix,
    ROPE5_OT_ResetMatrixItem,
    ROPE5_OT_RemoveMatrixItem,
    ROPE5_OT_CreateNewModel,
    ROPE5_OT_DeleteActiveModel,
    ROPE5_OT_ToggleLang,
    ROPE5_OT_KeySingleProp,
    ROPE5_OT_FitCurveLength,
    ROPE5_OT_RefreshStrands,
    ROPE5_OT_CreateCurveRig,
    ROPE5_OT_CreateBoneRig,
    ROPE5_OT_RebuildBoneWeights,
    ROPE5_OT_RemoveBoneRig,
    ROPE5_OT_CreateControlRig,
    ROPE5_OT_RemoveControlRig,
    ROPE5_OT_RefreshCurveRig,
    ROPE5_OT_RemoveCurveRig,
    ROPE5_OT_GenerateWeavingAnim,
    ROPE5_OT_AnimationPreset,
    ROPE5_OT_BakeAnimation,
    ROPE5_PT_MainHeaderPanel,
    ROPE5_PT_CurveRigSubPanel,
    ROPE5_PT_BoneRigSubPanel,
    ROPE5_PT_GlobalParamsSubPanel,
    ROPE5_PT_PerStrandSubPanel,
    ROPE5_OT_ApplyMaterial,
    ROPE5_OT_ClearMaterial,
    ROPE5_OT_MaterialPopup,
    ROPE5_PT_MatrixSubPanel,
    ROPE5_PT_MaterialSubPanel,
    ROPE5_PT_BakeSubPanel,
)


@persistent
def on_load_post(_dummy=None):
    init_scene_default_model()


def init_scene_default_model():
    for scene in bpy.data.scenes:
        root_props = getattr(scene, PROP_GROUP_NAME, None)
        if root_props is not None:
            ensure_default_model_exists(root_props)
            for m in root_props.models:
                sync_per_strand_items(m)
                if m.matrix_enabled:
                    sync_matrix_items_from_grid(m)
    return None


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    setattr(bpy.types.Scene, PROP_GROUP_NAME, PointerProperty(type=RopeStudio5XProps))
    if on_frame_change_post not in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.append(on_frame_change_post)
    if on_depsgraph_update_post not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(on_depsgraph_update_post)
    if on_render_pre not in bpy.app.handlers.render_pre:
        bpy.app.handlers.render_pre.append(on_render_pre)
    if on_load_post not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(on_load_post)
    bpy.app.timers.register(init_scene_default_model, first_interval=0.05)


def unregister():
    global _CURVE_REFRESH_TIMER_ACTIVE, _CURVE_REFRESH_LAST_CHANGE
    try:
        if bpy.app.timers.is_registered(_flush_curve_rig_refresh):
            bpy.app.timers.unregister(_flush_curve_rig_refresh)
    except Exception:
        pass
    _CURVE_REFRESH_PENDING.clear()
    _CURVE_REFRESH_TIMER_ACTIVE = False
    _CURVE_REFRESH_LAST_CHANGE = 0.0
    if on_frame_change_post in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.remove(on_frame_change_post)
    if on_depsgraph_update_post in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(on_depsgraph_update_post)
    if on_render_pre in bpy.app.handlers.render_pre:
        bpy.app.handlers.render_pre.remove(on_render_pre)
    if on_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(on_load_post)
    if hasattr(bpy.types.Scene, PROP_GROUP_NAME):
        delattr(bpy.types.Scene, PROP_GROUP_NAME)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
