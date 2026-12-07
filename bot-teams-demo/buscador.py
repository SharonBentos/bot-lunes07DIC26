# buscador.py — encuentra la parte de la guia que responde la pregunta.
# Es una busqueda simple por palabras (sin IA). En el reto real esto se
# reemplazaria por embeddings / busqueda semantica, pero la idea es la misma:
# primero BUSCAR en las guias, despues RESPONDER solo con lo encontrado.
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

STOPWORDS = set("""
a al algo como con cual cuales cuando de del donde el ella en es esta este
esto hay la las le lo los me mi mis no o para pero por puedo puede que se
si sin sobre su sus tengo un una unas uno unos y ya yo quiero hago hacer
necesito tiene tienen hola buenas buen dia tu te ser
""".split())


@dataclass
class Seccion:
    guia: str        # titulo de la guia (para citar)
    archivo: str     # nombre del archivo
    titulo: str      # titulo de la seccion
    perfiles: set    # colaborador / lider / partner
    texto: str


def normalizar(texto: str) -> list[str]:
    """minusculas, sin tildes, sin stopwords."""
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    palabras = re.findall(r"[a-z0-9]+", t)
    # "raiz" casera: cortamos plurales simples (vacaciones -> vacacione ~ vacacion)
    return [p[:-1] if p.endswith("s") and len(p) > 4 else p
            for p in palabras if p not in STOPWORDS and len(p) > 2]


def cargar_guias(carpeta: str = "guias") -> list[Seccion]:
    """Lee cada .md de la carpeta y lo parte por titulos '## '."""
    secciones = []
    for archivo in sorted(Path(carpeta).glob("*.md")):
        contenido = archivo.read_text(encoding="utf-8")
        guia = re.search(r"^# (.+)$", contenido, re.M)
        guia = guia.group(1).strip() if guia else archivo.stem
        perfiles = re.search(r"^Perfiles:\s*(.+)$", contenido, re.M | re.I)
        perfiles = ({p.strip().lower() for p in perfiles.group(1).split(",")}
                    if perfiles else {"colaborador", "lider", "partner"})
        for bloque in re.split(r"^## ", contenido, flags=re.M)[1:]:
            titulo, _, texto = bloque.partition("\n")
            secciones.append(Seccion(guia, archivo.name, titulo.strip(), perfiles, texto.strip()))
    return secciones


def buscar(pregunta: str, secciones: list[Seccion], perfil: str, top: int = 2,
           minimo: float = 0.34) -> list[Seccion]:
    """Devuelve las secciones mas parecidas a la pregunta, o [] si ninguna alcanza."""
    consulta = set(normalizar(pregunta))
    if not consulta:
        return []
    puntajes = []
    for s in secciones:
        if perfil not in s.perfiles:
            continue
        palabras_titulo = set(normalizar(s.titulo + " " + s.guia))
        palabras_texto = set(normalizar(s.texto))
        coincidencias = len(consulta & palabras_texto) + 1.5 * len(consulta & palabras_titulo)
        puntaje = coincidencias / len(consulta)
        if puntaje >= minimo:
            puntajes.append((puntaje, s))
    puntajes.sort(key=lambda x: x[0], reverse=True)
    return [s for _, s in puntajes[:top]]
