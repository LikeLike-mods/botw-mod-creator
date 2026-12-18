import oead
from botwlibs.data.game_paths import OUTPUT

chemin = OUTPUT / "MonMod" / "content" / "Actor" / "Pack" / "Weapon_Sword_001.sbactorpack"
archive = oead.Sarc(oead.yaz0.decompress(chemin.read_bytes()))

nom = "Actor/GeneralParamList/Weapon_Sword_001.bgparamlist"
params = oead.aamp.ParameterIO.from_binary(bytes(archive.get_file(nom).data))

print("Dégâts dans le mod :", params.objects["Attack"].params["Power"])