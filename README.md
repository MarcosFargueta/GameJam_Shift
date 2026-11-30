# SHIFT

> First-person wave shooter made in Unreal Engine 5 for **GitHub Game Off 2026**.
> Survive the zombie horde by shifting between dimensions — but you can only hurt them on one side.

![SHIFT cover](docs/img/cover.png) <!-- TODO: add a cover/screenshot -->

**▶ Play it on itch.io:** <!-- TODO: https://<user>.itch.io/shift -->

---

## About

SHIFT drops you into an abandoned shopping mall overrun by zombies. <!-- TODO: confirm setting -->
 Press **E** to shift dimension: the world changes its look (toon shader) and the rules change with it. Zombies can only be damaged in the **normal dimension**, so you have to decide when to shift, when to fight and when to run.

Survive every wave to win.

## Controls

| Action | Keyboard / Mouse |
|---|---|
| Move | `W` `A` `S` `D` |
| Look | Mouse |
| Shoot | Left mouse button |
| Shift dimension | `E` |
| Pause | `Esc` |

<!-- TODO: check jump/reload/sprint keys against IMC_Default -->

Volume and mouse sensitivity can be changed in **Options** and are saved between sessions.

## Features

- Wave-based zombie survival with growing count, speed, health and damage per wave
- Dimension shift mechanic with its own shader, SFX and HUD feedback
- Zombie AI built with State Tree (patrol, chase, attack)
- Main menu, pause, options, credits, game over and victory screens
- Custom toon shader for environment and enemies

## Team — MSON DevTeam

| Who | Role |
|---|---|
| Oscar (BerserkurNokk) | Programming |
| Marcos Fargueta | Programming, Game Dosing |
| Sara Caro (NayruCreative) | Art, Level Design |
| Sergi Beltran | Art|

## Building from source

Requirements:
- **Unreal Engine 5.8**
- **Git LFS** (assets are stored with LFS)
- Windows 10/11

```powershell
git lfs install
git clone https://github.com/MarcosFargueta/GameJam_Shift.git
```

1. Open `GamePR/GamePR.uproject` with UE 5.8.
2. The default map is `Lvl_MainMenu` (`/Game/SHIFT/Maps/Test/`); the playable level is `LVL_2`.
3. To package: **Platforms → Windows → Package Project**.

### Project layout

```
GamePR/Content/SHIFT/
├── Art/          UI, menus, fonts
├── Audio/        SFX and music
├── Characters/   Player (BP_FPS_Char) and enemy (ZombieAI_BP)
├── Core/         Game mode
├── Gameplay/     Wave manager and game managers
├── Input/        Input actions and mapping contexts
└── Maps/         Levels
```

## Credits & third-party assets

<!-- TODO: list every external asset pack, font, sound and music with its license.
     Game Off requires that you have the rights to use everything in the game. -->
- Fonts: Permanent Marker (Google Fonts, Apache 2.0), Mockup Round <!-- TODO: license -->
- Unreal Engine First Person template

## License

<!-- TODO: pick a license. Game Off asks for the source to be public on GitHub;
     an open-source license is recommended (e.g. MIT for code). -->
