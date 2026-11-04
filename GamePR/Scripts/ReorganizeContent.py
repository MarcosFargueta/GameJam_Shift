"""
Reorganiza el contenido de la plantilla First Person dentro de /Game/SHIFT.

Ejecutar DENTRO del editor de Unreal:
    Tools -> Execute Python Script...  (o File -> Execute Python Script)
    y seleccionar este fichero.

Antes de ejecutarlo:
    1. File -> New Level -> Empty Level (no hace falta guardarlo).
       Un mapa abierto no se puede mover.
    2. Guardar todo (Ctrl+Shift+S) y, si usáis control de versiones, tener commit hecho.

Fases:
    FASE 1 (MOVE)   -> mueve los assets. UE deja redirectors en las rutas antiguas.
    FASE 2 (FIXUP)  -> actualiza las referencias y borra los redirectors.
Por defecto solo hace la FASE 1. Comprueba que todo abre bien y vuelve a
ejecutarlo con RUN_FIXUP = True (o haz el Fix Up a mano desde el Content Browser).
"""

import unreal

DRY_RUN = False      # True = solo imprime lo que haría, sin mover nada
RUN_MOVE = True
RUN_FIXUP = False    # ponlo a True en la segunda pasada

# Carpeta origen -> carpeta destino (se respeta la estructura interna)
FOLDER_MOVES = [
    ("/Game/Input",                         "/Game/SHIFT/Input"),
    ("/Game/FirstPerson/Anims",             "/Game/SHIFT/Characters/Player/Anims"),
    ("/Game/Characters/Mannequins",         "/Game/SHIFT/Characters/Mannequins"),
    ("/Game/LevelPrototyping/Interactable", "/Game/SHIFT/Gameplay/Interactables"),
    ("/Game/LevelPrototyping/Materials",    "/Game/SHIFT/Art/Prototype/Materials"),
    ("/Game/LevelPrototyping/Meshes",       "/Game/SHIFT/Art/Prototype/Meshes"),
    ("/Game/LevelPrototyping/Textures",     "/Game/SHIFT/Art/Prototype/Textures"),
]

# Asset concreto -> carpeta destino (mantiene el nombre)
ASSET_MOVES = [
    ("/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode",         "/Game/SHIFT/Core"),
    ("/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController", "/Game/SHIFT/Core"),
    ("/Game/FirstPerson/Blueprints/BP_FirstPersonCameraManager",    "/Game/SHIFT/Core"),
    ("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter",        "/Game/SHIFT/Characters/Player"),
    ("/Game/FirstPerson/MI_FirstPersonColorway",                    "/Game/SHIFT/Characters/Player/Materials"),
    ("/Game/FirstPerson/Lvl_FirstPerson",                           "/Game/SHIFT/Maps/Test"),
]

EAL = unreal.EditorAssetLibrary


def package_name(object_path):
    """'/Game/A/B.B' -> '/Game/A/B'"""
    return object_path.split(".")[0]


def move(src, dst):
    if not EAL.does_asset_exist(src):
        unreal.log_warning(f"[SKIP] no existe: {src}")
        return False
    if EAL.does_asset_exist(dst):
        unreal.log_warning(f"[SKIP] ya existe destino: {dst}")
        return False
    if DRY_RUN:
        unreal.log(f"[DRY] {src}  ->  {dst}")
        return True
    ok = EAL.rename_asset(src, dst)
    (unreal.log if ok else unreal.log_error)(f"[{'OK' if ok else 'FAIL'}] {src}  ->  {dst}")
    return ok


def build_plan():
    plan = []
    for src_dir, dst_dir in FOLDER_MOVES:
        for obj in EAL.list_assets(src_dir, recursive=True, include_folder=False):
            src = package_name(obj)
            plan.append((src, dst_dir + src[len(src_dir):]))
    for src, dst_dir in ASSET_MOVES:
        plan.append((src, f"{dst_dir}/{src.rsplit('/', 1)[1]}"))
    return plan


def run_move():
    plan = build_plan()
    unreal.log(f"=== FASE 1: moviendo {len(plan)} assets ===")
    ok = fail = 0
    with unreal.ScopedSlowTask(len(plan), "Reorganizando contenido SHIFT...") as task:
        task.make_dialog(True)
        for src, dst in plan:
            if task.should_cancel():
                break
            task.enter_progress_frame(1, src)
            if move(src, dst):
                ok += 1
            else:
                fail += 1
    if not DRY_RUN:
        EAL.save_directory("/Game", only_if_is_dirty=True, recursive=True)
    unreal.log(f"=== FASE 1 terminada: {ok} movidos, {fail} saltados/fallidos ===")


def run_fixup():
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(
        package_paths=["/Game"],
        recursive_paths=True,
        class_paths=[unreal.TopLevelAssetPath("/Script/CoreUObject", "ObjectRedirector")],
    )
    redirectors = [a.get_asset() for a in registry.get_assets(flt)]
    redirectors = [r for r in redirectors if r]
    unreal.log(f"=== FASE 2: {len(redirectors)} redirectors encontrados ===")
    if redirectors and not DRY_RUN:
        unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers(redirectors)
        EAL.save_directory("/Game", only_if_is_dirty=True, recursive=True)
    unreal.log("=== FASE 2 terminada ===")


if RUN_MOVE:
    run_move()
if RUN_FIXUP:
    run_fixup()
