# Project drawings
Put SVGs in the `images/` folder of each project's own repository. The build finds them by the end of the file name (not case sensitive) and copies them into the site.

| File name ends in | Used for |
|---|---|
| `-NE.svg` | Project menu card |
| `-Top.svg` | Image box on the project guide page |
| `_V5.2-NE.svg`, `_V5.1-NE.svg` | Version selector. The menu shows the highest version. |

Expected files:

- `iPod_5G-7G_Clickwheels_Center_Buttons/images/iPod_5G_Clickwheel-NE.svg` and `...-Top.svg`
- `iPod_Dual_Flash_Card_Brackets/images/iPod_Dual_Flash_Card_Bracket-NE.svg` and `...-Top.svg`
- `iPod_5G-7G_Shell/images/iPod_Shell_V5.2-NE.svg` and `iPod_Shell_V5.1-NE.svg`

The site has a dark background, so use light lines. A push to a project repo does not rebuild the site by itself; run the Pages workflow.
