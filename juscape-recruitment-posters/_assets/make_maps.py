"""Draw the campaign's world graphics from hand-made coarse continent outlines (no downloaded data).

Writes into this folder:
  worldmap-dots.png   dotted equirectangular world map (transparent, ivory dots), 1080 wide
  globe-top.png       top-down desk globe (orthographic), transparent background
"""
import os
import numpy as np
from matplotlib.path import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))

# coarse outlines, (lon, lat)
LAND = {
 "namerica": [(-168,66),(-162,70),(-140,70),(-125,70),(-110,73),(-95,72),(-80,73),(-65,62),(-60,55),(-55,52),(-66,45),(-70,42),(-76,38),(-76,35),(-81,31),(-80,25),(-82,27),(-84,30),(-90,29),(-97,27),(-97,22),(-94,18),(-90,21),(-87,21),(-88,16),(-83,15),(-83,10),(-79,9),(-77,8),(-80,8),(-85,11),(-92,14),(-105,20),(-110,24),(-112,29),(-115,30),(-117,33),(-121,35),(-124,40),(-124,47),(-128,51),(-133,56),(-140,60),(-150,60),(-155,58),(-162,58),(-165,62)],
 "greenland": [(-52,60),(-44,60),(-40,65),(-22,70),(-20,76),(-18,81),(-35,83),(-60,82),(-72,78),(-58,75),(-54,70),(-52,66)],
 "samerica": [(-77,8),(-72,12),(-64,10),(-60,8),(-52,5),(-50,0),(-44,-2),(-35,-5),(-35,-9),(-39,-15),(-40,-22),(-48,-26),(-53,-34),(-58,-38),(-62,-40),(-65,-45),(-68,-50),(-70,-54),(-74,-52),(-75,-45),(-73,-37),(-71,-30),(-70,-18),(-76,-14),(-80,-6),(-81,-2),(-80,1),(-78,3)],
 "eurasia": [(-10,36),(-9,43),(-2,43),(-5,48),(-1,49),(4,52),(8,54),(9,57),(12,56),(14,54),(20,55),(22,59),(28,60),(24,65),(17,62),(19,60),(16,56),(11,59),(5,58),(6,62),(14,68),(20,70),(26,71),(33,69),(40,67),(44,68),(54,68),(60,69),(68,72),(73,72),(80,73),(88,75),(100,77),(105,78),(113,74),(125,73),(140,72),(150,71),(160,70),(170,70),(180,68),(180,65),(178,64),(170,60),(163,58),(160,54),(156,51),(156,57),(162,61),(150,59),(142,59),(137,54),(141,53),(140,48),(135,43),(130,42),(129,36),(126,35),(126,38),(121,40),(118,38),(122,37),(120,32),(122,30),(120,26),(116,23),(110,21),(108,22),(106,18),(109,12),(105,9),(103,11),(100,13),(99,9),(101,6),(104,1),(101,2),(98,8),(98,16),(94,17),(92,22),(88,22),(86,20),(80,15),(80,10),(77,8),(73,16),(72,21),(68,23),(62,25),(58,25),(59,22),(57,18),(52,16),(45,13),(43,13),(39,21),(35,28),(34,30),(32,31),(35,33),(36,36),(30,37),(27,37),(26,40),(23,40),(22,37),(20,40),(19,42),(13,46),(12,44),(16,41),(18,40),(16,38),(12,38),(10,44),(7,44),(3,43),(3,42),(0,39),(-2,37),(-6,36)],
 "africa": [(-17,21),(-17,15),(-15,11),(-13,8),(-8,4),(-2,5),(4,6),(9,4),(9,1),(13,-5),(12,-12),(14,-22),(17,-29),(18,-34),(22,-34),(27,-33),(32,-29),(33,-25),(35,-24),(35,-18),(40,-15),(40,-10),(39,-5),(42,0),(46,3),(51,11),(44,11),(43,13),(38,18),(35,24),(33,28),(32,31),(29,31),(25,32),(20,31),(19,30),(15,32),(11,33),(10,37),(5,37),(-1,35),(-6,36),(-9,32),(-10,29),(-13,27),(-15,24)],
 "madagascar": [(44,-25),(47,-25),(50,-15),(49,-12),(44,-17)],
 "australia": [(114,-22),(114,-26),(115,-34),(118,-35),(124,-34),(131,-31),(135,-35),(138,-35),(140,-38),(147,-39),(150,-37),(153,-30),(153,-25),(146,-19),(145,-15),(142,-11),(141,-17),(136,-15),(136,-12),(131,-11),(127,-14),(122,-17)],
 "uk": [(-5,50),(1,51),(2,53),(0,54),(-2,56),(-2,58),(-5,58),(-6,56),(-3,54),(-5,52)],
 "ireland": [(-10,52),(-6,52),(-6,55),(-8,55),(-10,54)],
 "iceland": [(-24,64),(-14,64),(-14,66),(-22,66)],
 "japan": [(130,31),(132,34),(136,34),(140,35),(142,40),(141,45),(140,42),(137,37),(133,35)],
 "sumatra": [(95,5),(98,4),(104,-2),(106,-6),(102,-4),(97,1)],
 "borneo": [(109,2),(111,1),(117,7),(119,1),(116,-4),(110,-3)],
 "java": [(105,-6),(114,-7),(114,-8.5),(106,-7.5)],
 "newguinea": [(131,-1),(138,-2),(145,-5),(150,-10),(142,-9),(138,-8),(134,-4)],
 "philippines": [(120,18),(122,18),(126,7),(122,7)],
 "nz": [(172,-35),(178,-38),(174,-42),(167,-46),(170,-44)],
 "srilanka": [(80,10),(82,7),(81,6),(80,7)],
}
PATHS = [Path(np.array(p, dtype=float)) for p in LAND.values()]


def is_land(lon, lat):
    pts = np.column_stack([lon.ravel(), lat.ravel()])
    m = np.zeros(len(pts), bool)
    for p in PATHS:
        m |= p.contains_points(pts)
    return m.reshape(lon.shape)


def dot_map(width=1080, lat_top=80, lat_bot=-58, step=11, r=2.6, colour=(244, 238, 227), name="worldmap-dots.png"):
    scale = width / 360.0
    height = int((lat_top - lat_bot) * scale)
    S = 3  # supersample
    im = Image.new("RGBA", (width * S, height * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    xs = np.arange(step / 2, width, step)
    ys = np.arange(step / 2, height, step)
    X, Y = np.meshgrid(xs, ys)
    lon = X / scale - 180
    lat = lat_top - Y / scale
    land = is_land(lon, lat)
    for x, y in zip(X[land], Y[land]):
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=colour + (255,))
    im = im.resize((width, height), Image.LANCZOS)
    im.save(os.path.join(HERE, name))
    print(name, im.size)


def globe(size=640, lon0=62, lat0=28):
    R = size / 2
    y, x = np.mgrid[0:size, 0:size] + 0.5
    nx, ny = (x - R) / R, (R - y) / R
    rho2 = nx ** 2 + ny ** 2
    inside = rho2 <= 1
    nz = np.sqrt(np.clip(1 - rho2, 0, 1))
    phi0, lam0 = np.radians(lat0), np.radians(lon0)
    lat = np.arcsin(np.clip(nz * np.sin(phi0) + ny * np.cos(phi0), -1, 1))
    lon = lam0 + np.arctan2(nx, nz * np.cos(phi0) - ny * np.sin(phi0))
    lon_d = (np.degrees(lon) + 180) % 360 - 180
    lat_d = np.degrees(lat)
    land = is_land(lon_d, lat_d) & inside

    ocean = np.array([24, 52, 86], float)      # subtle navy
    landc = np.array([233, 222, 196], float)   # ivory parchment
    img = np.where(land[..., None], landc, ocean)
    # graticule every 30 degrees, thin gold
    grat = ((np.abs(((lat_d + 90) % 30) - 15) > 14.55) | (np.abs(((lon_d + 180) % 30) - 15) > 14.6)) & inside
    gold = np.array([200, 168, 104], float)
    img = np.where(grat[..., None], img * 0.55 + gold * 0.45, img)
    # lighting: key light from upper left
    lx, ly, lz = -0.45, 0.5, 0.74
    lam = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    shade = 0.42 + 0.68 * lam
    img = img * shade[..., None]
    spec = np.clip((nx * lx + ny * ly + nz * lz), 0, 1) ** 70 * 55
    img = np.clip(img + spec[..., None], 0, 255)
    alpha = np.clip((1 - np.sqrt(rho2)) * R * 1.5, 0, 1) * 255
    out = np.dstack([img, alpha]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(os.path.join(HERE, "globe-top.png"))
    print("globe-top.png", size)


if __name__ == "__main__":
    dot_map()
    dot_map(width=1500, step=12, r=3.0, colour=(232, 196, 120), name="worldmap-gold-large.png")
    globe()
