"""Cross-check rendered guide table arithmetic, receipt example and recipe facts."""
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT / path).read_text(encoding="utf-8")
class Table(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], None, None
        self.body, self.foot = False, False
        self.footer = []
    def handle_starttag(self, tag, attrs):
        if tag == "tbody": self.body = True
        if tag == "tfoot": self.foot = True
        if tag == "tr" and (self.body or self.foot): self.row = []
        if tag in {"th","td"} and self.row is not None: self.cell = ""
    def handle_data(self, data):
        if self.cell is not None: self.cell += data
    def handle_endtag(self, tag):
        if tag in {"th","td"} and self.cell is not None:
            self.row.append(self.cell.strip())
            self.cell = None
        if tag == "tr" and self.row is not None:
            (self.footer if self.foot else self.rows).append(self.row)
            self.row = None
        if tag == "tbody": self.body = False
        if tag == "tfoot": self.foot = False

def number(s): return int(s.replace(".", ""))
def money(s): return Decimal(s.replace(" €", "").replace(",", "."))
guide = read("guias/tres-cenas.html")
p = Table()
p.feed(guide)
assert len(p.rows) == 10
expected = {
    "Pasta seca (g)":320, "Cebolla (g)":100+150+200, "Patata (g)":300+800,
    "Tomate triturado (g)":300+200, "Calabacín (g)":400, "Lentejas escurridas (g)":600,
    "Zanahoria (g)":200, "Pimiento (g)":200, "Aceite (ml)":25+20+30, "Ajo (dientes)":2,
}
assert {r[0]:number(r[1]) for r in p.rows} == expected
assert len(p.footer) == 1
total = Decimal("0")
for name, need, stock, lack, purchase, leftover, amount in p.rows:
    need, stock, lack, leftover = map(number,(need,stock,lack,leftover))
    assert lack == max(need-stock,0), name
    if purchase == "No comprar":
        count, pack, price = 0, 0, Decimal(0)
    else:
        match = re.fullmatch(r"(\d+) × ([\d.]+) (g|ml|dientes) a (\d+,\d{2}) €",purchase)
        assert match, name
        count, pack, unit, price = match.groups()
        assert name.endswith(f"({unit})")
        count,pack,price=int(count),number(pack),money(price)
        assert count == (lack+pack-1)//pack, name
    assert stock+count*pack-need == leftover >= 0, name
    assert count*price == money(amount), name
    total += money(amount)
assert total == money(p.footer[0][-1]) == Decimal("10.25")
# Cross-check shared ingredients against published ingredient lists, not only guide prose.
for path, items in {
    "recetas/pasta-tomate-calabacin.html":["320 g de pasta seca","400 g de calabacín","300 g de tomate triturado","100 g de cebolla","2 dientes de ajo","25 ml de aceite de oliva"],
    "recetas/lentejas-verduras.html":["600 g de lentejas cocidas y escurridas","300 g de patatas","200 g de zanahorias","150 g de cebolla","200 g de tomate triturado","20 ml de aceite de oliva"],
    "recetas/patatas-pimiento-cebolla.html":["800 g de patatas","200 g de pimiento rojo","200 g de cebolla","30 ml de aceite de oliva"],
}.items():
    html = read(path)
    for item in items: assert f"<li>{item}</li>" in html, (path,item)
assert "precios son inventados" in guide
assert "No incluye el plato principal" in guide
tickets = read("guias/tickets.html")
assert Decimal("1.25")*2-Decimal(".30")+Decimal(".400")*2 == Decimal("3.00")
for value in ["2,50 €","2,20 €","0,80 €","3,00 €","2,20 €/kg","2,00 €/kg","ticket ficticio"]:
    assert value in tickets, value
for file in sorted((ROOT/"recetas").glob("*.html")):
    if file.name == "index.html": continue
    assert "pendiente de prueba culinaria documentada" in file.read_text(), file
    assert "equipo editorial" not in file.read_text(), file
print("OK: 10 shopping rows, 16 recipe quantities, 10.25 EUR total, receipt example, 6 honest recipe disclosures.")
