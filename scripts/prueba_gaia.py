from astropy.coordinates import Angle
from astroquery.vizier import Vizier

vizier = Vizier(vizier_server="vizier.cfa.harvard.edu")
result = vizier.query_region("3C 273", radius=Angle(0.1, "deg"), catalog='GSC')

print("SE USA ASÍ:")
print(result)
