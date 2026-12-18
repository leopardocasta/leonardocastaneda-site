"""Builds the Full Archive page (archive.html) and adds it to the Works menu.
Each section is a list of (image, caption, link). Edit and re-run to add works."""
import json, sys
from pathlib import Path

root = Path(sys.argv[1])
c = json.loads((root / "content.json").read_text())

SECTIONS = [
 ("drawings", [
  ("2022 drawing of patterned biome leo castaneda.jpg", "Drawing of Patterned Biome, 2022", "drawings.html"),
  ("2013 hyper object drawing leo castaneda.jpg", "Hyper Object Drawing, 2013", "drawings.html"),
 ]),
 ("paintings", [
  ("traveller palm other leo castaneda.jpg", "Traveller Palm Other", "paintings.html"),
  ("other embodiment_ornamented drone lander hd.jpg", "Embodiment Drone Lander, 2023", "paintings.html"),
  ("other embodiment_pause menu instrument(1).jpg", "Embodiment BW Instrument 01, 2023", "paintings.html"),
  ("04 l1withbwoverlayvisor painting leo castaneda945x563.jpg", "L1 with BW Visor, 2021", "paintings.html"),
  ("purple 11x14 small painting.jpg", "Other in Training Rooms, 2021", "paintings.html"),
  ("l1 flyover.jpg", "L1 Flythrough, 2021", "paintings.html"),
  ("interior 30x24 painting s l.jpg", "Living Interior, 2021", "paintings.html"),
  ("text-ure on uv map m.jpg", "Text-Ur-UVMap, 2016", "paintings.html"),
  ("unreal -engine - painting leo castaneda.jpg", "Unreal Painting, 2016", "paintings.html"),
  ("item showroom highresolution screenshot -137 hd.jpg", "Item Showroom High Resolution Screenshot #137, 2015", "paintings.html"),
  ("item showroom highresolution screenshot -175.jpg", "Item Showroom High Resolution Screenshot #175, 2015", "paintings.html"),
  ("leo castaneda ultra hd inv boss.jpg", "First Boss Inverted and Expanded View, 2015", "paintings.html"),
  ("castaneda_image19.jpg", "Other World Texture, 2012", "paintings.html"),
  ("leo castaneda level one-four.jpg", "Level One-Eight, 2010", "paintings.html"),
  ("leo castaneda level one-six.jpg", "Level One-Six, 2010", "paintings.html"),
  ("level one2.jpg", "Level One, 2009", "paintings.html"),
 ]),
 ("interactive works", [
  ("touch terraforming.jpg", "Camoflux: Levels & Bosses, video game", "video-games.html"),
  ("screenshot01538 amazon future biome.png", "Camoflux: Levels & Bosses, video game", "video-games.html"),
  ("07 levelsbosses pause menu(1).jpg", "Camoflux: Levels & Bosses, pause menu", "video-games.html"),
  ("2026 camoflux recall grotto hd screenshot.jpg", "Camoflux: Recall Grotto, Whitney artport, 2026", "whitney-artport.html"),
  ("2026 camoflux recall grotto artport screenshot.jpg", "Camoflux: Recall Grotto, Whitney artport, 2026", "whitney-artport.html"),
  ("highresscreenshot003861899x946.jpg", "Intensity Testing, virtual environment, 2021", "mud.html"),
  ("otroinventariolevelsandbosses2021800p.jpg", "Otro Inventario, game prototype, 2021", "hek.html"),
  ("01 gestacion jardin.jpg", "Gestación: Jardín Oculto, video game, 2020", "museo-la-tertulia.html"),
  ("jardin oculto 04.jpg", "Gestación: Jardín Oculto, video game, 2020", "museo-la-tertulia.html"),
  ("vr hoodie in action irl miami leo castaneda.jpg", "Items in Varied Renders, VR wearable, IRL Institute", "irl-instituremiami.html"),
  ("leo castaneda portable item crop 02 khoj new delhi gaming.jpg", "Portable Other, VR installation, Khoj, 2015", "khoj.html"),
  ("leo castaneda item khoj vr 3d model.jpg", "Portable Other, VR model, Khoj, 2015", "khoj.html"),
 ]),
 ("installations", [
  ("2026 whitney biennial incendio igapo installation films about artists.jpg", "Camoflux: Incendio Igapó, Whitney Biennial, 2026", "whitney-biennial.html"),
  ("2026 whitney biennial two views films about artists.jpg", "Camoflux: Incendio Igapó, Whitney Biennial, 2026", "whitney-biennial.html"),
  ("2026 elektra machine mangrove nina gibelin souchon 09064.jpg", "Camoflux: Machine Mangrove, ELEKTRA, 2026", "elektra-biennial.html"),
  ("2026 elektra machine mangrove nina gibelin souchon 08114.jpg", "Camoflux: Machine Mangrove, ELEKTRA, 2026", "elektra-biennial.html"),
  ("levels - bosses camoflux mangrove biome 2023-24 perez art museum miami med leo castaneda.jpg", "Camoflux Mangrove Biome, PAMM, 2023-24", "camofluxmangrovebiome.html"),
  ("leocastaneda_zeb8739_final crop.jpg", "Herramientas, Locust Projects, 2022", "locust-projects.html"),
  ("leocastaneda_zeb8714_final crop.jpg", "Herramientas, Locust Projects, 2022", "locust-projects.html"),
  ("leocastaneda_zeb8883_final.jpg", "Herramientas, Locust Projects, 2022", "locust-projects.html"),
  ("04_hek_2021_instal.jpg", "Levels and Bosses Game Booth Prototype, HEK Basel, 2021", "hek.html"),
  ("02 2021 mud found.jpg", "Intensity Testing, MUD Foundation, 2021", "mud.html"),
  ("_dsf8771.jpg", "Intensity Testing, MUD Foundation, 2021", "mud.html"),
  ("acsf vitrine 2019 leo castaneda oolite.jpg", "Inventory, Oolite Arts, 2019", "oolite-arts.html"),
  ("art center vitrine oolite s leo castaneda.jpg", "Inventory, Oolite Arts, 2019", "oolite-arts.html"),
  ("irl closing collage room with people.jpg", "Items in Varied Renders, IRL Institute", "irl-instituremiami.html"),
  ("khoj of gaming leo castaneda 2015 03.jpg", "Portable Other, Khoj, New Delhi, 2015", "khoj.html"),
 ]),
 ("video + animation", [
  ("2026 camoflux incendio igapo 360 red plus green.jpg", "Camoflux: Incendio Igapó 360, 2026", "whitney-biennial.html"),
  ("2026 camoflux incendio igapo 360 vertical.jpg", "Camoflux: Incendio Igapó 360, 2026", "whitney-biennial.html"),
  ("02 mangrove biome leo castaneda single channel leo castaneda levels and bosses camoflux mangrov-crop-u335277.jpg", "Camoflux Mangrove Biome, three-channel video, 2023-24", "camofluxmangrovebiome.html"),
  ("leo castaneda wolfsonian on site 01.jpg", "Live Inventory, 3D animation, The Wolfsonian, 2019", "wolfsonian.html"),
  ("leo castaneda wolfsonian 2019 03.jpg", "Live Inventory, 3D animation, The Wolfsonian, 2019", "wolfsonian.html"),
  ("leo castaneda level one-preview 05.jpg", "First Boss Encounter 001, CGI film, 2017", "bronxmuseum.html"),
 ]),
 ("furniture + sculpture", [
  ("2026 camoflux world inventory gansevoort tim kovolinko.jpg", "Camoflux World Inventory, public sculpture, 2026", "art-of-the-game.html"),
  ("2026 camoflux world inventory art of the game.jpg", "Camoflux World Inventory, The Art of the Game, 2026", "art-of-the-game.html"),
  ("levels - bosses camoflux mangrove biome 2023-24 perez art museum miami med leo castaneda rock exterior s.jpg", "Mangrove Biome furniture, PAMM, 2023-24", "camofluxmangrovebiome.html"),
  ("levels - bosses camoflux mangrove biome 2023-24 perez art museum miami med leo castaneda maloca interior s-crop-u335264.jpg", "Mangrove Biome maloca, PAMM, 2023-24", "camofluxmangrovebiome.html"),
  ("castaneda_image02.jpg", "VR Furniture and Sculptures, 2013-present", "vrfurnitureandsculptures.html"),
  ("castaneda_leo_02.jpg", "VR Furniture and Sculptures, 2013-present", "vrfurnitureandsculptures.html"),
  ("2014 vr space horse hangar.jpg", "VR Space Horse Hangar, 2014", "vrfurnitureandsculptures.html"),
  ("leo castaneda vr 01 sculpture.jpg", "VR Sculpture", "vrfurnitureandsculptures.html"),
  ("leo castaneda vr 02 poster.jpg", "Boss Extension, VR sculpture, 2013", "vrfurnitureandsculptures.html"),
  ("leo castaneda portable item khoj india vertical.jpg", "Portable Item, Khoj, 2015", "khoj.html"),
  ("02 overhead vr sculpture 5.jpg", "Items in Varied Renders, VR sculpture", "irl-instituremiami.html"),
 ]),
]

for _, items in SECTIONS:
    for src, _, _ in items:
        assert (root / "docs/images" / src).exists(), src

blocks = [{"type": "heading", "x": 20, "w": 890, "gap": 55, "text": "full archive", "minHeight": 58, "size": 24, "color": "#000000", "align": "left"}]
for title, items in SECTIONS:
    blocks.append({"type": "heading", "x": 20, "w": 890, "gap": 60, "text": title, "minHeight": 34, "size": 18, "color": "#3c3c3c", "align": "left"})
    blocks.append({"type": "grid", "x": 20, "w": 890, "gap": 14,
                   "items": [{"src": s, "title": t, "link": l} for s, t, l in items]})
blocks[-1]["gap"] = 14
page = {"file": "archive.html", "title": "Full Archive", "background": {"color": "#FFFFFF"}, "padBottom": 120, "blocks": blocks}
c["pages"] = [p for p in c["pages"] if p["file"] != "archive.html"] + [page]

works = next(p for p in c["pages"] if p["file"] == "works.html")["blocks"][0]["children"]
if not any(h.get("link") == "archive.html" for h in works):
    works.append({"type": "heading", "link": "archive.html", "x": 22, "w": 258, "gap": 47, "text": "full archive", "minHeight": 31, "size": 18, "color": "#3c3c3c", "align": "center"})
(root / "content.json").write_text(json.dumps(c, ensure_ascii=False, indent=1))
print("archive:", sum(len(i) for _, i in SECTIONS), "works")
