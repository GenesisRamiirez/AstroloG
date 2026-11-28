from simcampo.models import Limites, Observador, objetivo_desde_texto

print(Observador(lat=8.79, lon=-70.87, altura_m=3600))
print(Limites())
print(objetivo_desde_texto("05h35m17s", "-05d23m28s"))

try:
    Observador(lat=200, lon=0)
except Exception as e:
    print("Error esperado:", e)
