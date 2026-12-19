"""The municipalities of the two cohesion regions with their statistical region, administrative unit and an
approximate population in thousands (used only to rank the municipalities by size)."""

STAT = {"01": "Pomurska", "02": "Podravska", "03": "Koroška", "04": "Savinjska", "05": "Zasavska", "06": "Posavska",
        "07": "Jugovzhodna Slovenija", "08": "Osrednjeslovenska", "09": "Gorenjska", "10": "Primorsko-notranjska",
        "11": "Goriška", "12": "Obalno-kraška"}
WEST = ("08", "09", "11", "12")

TABLE = """
061|Ljubljana|08|Ljubljana|295
052|Kranj|09|Kranj|57
050|Koper|12|Koper|54
023|Domžale|08|Domžale|37
084|Nova Gorica|11|Nova Gorica|32
043|Kamnik|08|Kamnik|30
122|Škofja Loka|09|Škofja Loka|23
032|Grosuplje|08|Grosuplje|22
041|Jesenice|09|Jesenice|21
102|Radovljica|09|Radovljica|19
001|Ajdovščina|11|Ajdovščina|19
140|Vrhnika|08|Vrhnika|18
090|Piran|12|Piran|18
039|Ivančna Gorica|08|Grosuplje|17
040|Izola|12|Izola|17
071|Medvode|08|Ljubljana|17
131|Tržič|09|Tržič|15
064|Logatec|08|Logatec|14
111|Sežana|12|Sežana|14
008|Brezovica|08|Ljubljana|13
036|Idrija|11|Idrija|12
123|Škofljica|08|Ljubljana|12
128|Tolmin|11|Tolmin|11
117|Šenčur|09|Kranj|9
072|Mengeš|08|Domžale|8
003|Bled|09|Radovljica|8
021|Dobrova - Polhov Gradec|08|Ljubljana|8
012|Cerklje na Gorenjskem|09|Kranj|7.8
037|Ig|08|Ljubljana|7.6
027|Gorenja vas - Poljane|09|Škofja Loka|7.6
146|Železniki|09|Škofja Loka|6.7
022|Dol pri Ljubljani|08|Ljubljana|6.5
183|Šempeter - Vrtojba|11|Nova Gorica|6.3
164|Komenda|08|Kamnik|6.3
068|Lukovica|08|Domžale|6
136|Vipava|11|Ajdovščina|5.7
007|Brda|11|Nova Gorica|5.6
194|Šmartno pri Litiji|08|Litija|5.6
077|Moravče|08|Domžale|5.5
082|Naklo|09|Kranj|5.5
053|Kranjska Gora|09|Jesenice|5.3
004|Bohinj|09|Radovljica|5.2
044|Kanal|11|Nova Gorica|5.2
138|Vodice|08|Ljubljana|5
075|Miren - Kostanjevica|11|Nova Gorica|4.9
147|Žiri|09|Škofja Loka|4.9
005|Borovnica|08|Vrhnika|4.6
035|Hrpelje - Kozina|12|Sežana|4.6
201|Renče - Vogrsko|11|Nova Gorica|4.4
014|Cerkno|11|Idrija|4.4
134|Velike Lašče|08|Ljubljana|4.4
192|Žirovnica|09|Jesenice|4.4
019|Divača|12|Sežana|4.2
046|Kobarid|11|Tolmin|4.1
020|Dobrepolje|08|Grosuplje|4
186|Trzin|08|Domžale|3.9
095|Preddvor|09|Kranj|3.7
208|Log - Dragomer|08|Vrhnika|3.6
049|Komen|12|Sežana|3.5
213|Ankaran|12|Koper|3.2
006|Bovec|11|Tolmin|3.1
162|Horjul|08|Ljubljana|3
207|Gorje|09|Radovljica|2.8
163|Jezersko|09|Kranj|0.6
070|Maribor|02|Maribor|113
011|Celje|04|Celje|49
085|Novo mesto|07|Novo mesto|37
133|Velenje|04|Velenje|33
113|Slovenska Bistrica|02|Slovenska Bistrica|26
054|Krško|06|Krško|26
096|Ptuj|02|Ptuj|24
009|Brežice|06|Brežice|24
190|Žalec|04|Žalec|21
120|Šentjur|04|Šentjur|19
080|Murska Sobota|01|Murska Sobota|18
110|Sevnica|06|Sevnica|17
094|Postojna|10|Postojna|17
112|Slovenj Gradec|03|Slovenj Gradec|17
129|Trbovlje|05|Trbovlje|16
142|Zagorje ob Savi|05|Zagorje ob Savi|16
048|Kočevje|07|Kočevje|16
114|Slovenske Konjice|04|Slovenske Konjice|15
060|Litija|05|Litija|15
017|Črnomelj|07|Črnomelj|14
057|Laško|04|Laško|13
038|Ilirska Bistrica|10|Ilirska Bistrica|13
130|Trebnje|07|Trebnje|13
087|Ormož|02|Ormož|12
160|Hoče - Slivnica|02|Maribor|11.5
063|Ljutomer|01|Ljutomer|11
103|Ravne na Koroškem|03|Ravne na Koroškem|11
106|Rogaška Slatina|04|Šmarje pri Jelšah|11
013|Cerknica|10|Cerknica|11
059|Lendava|01|Lendava|10
124|Šmarje pri Jelšah|04|Šmarje pri Jelšah|10
104|Ribnica|07|Ribnica|9.5
034|Hrastnik|05|Hrastnik|9
139|Vojnik|04|Celje|9
025|Dravograd|03|Dravograd|8.9
126|Šoštanj|04|Velenje|8.7
058|Lenart|02|Lenart|8.5
029|Gornja Radgona|01|Gornja Radgona|8.4
073|Metlika|07|Metlika|8.3
118|Šentilj|02|Pesnica|8.3
002|Beltinci|01|Murska Sobota|8
098|Rače - Fram|02|Maribor|7.6
089|Pesnica|02|Pesnica|7.5
119|Šentjernej|07|Novo mesto|7.2
026|Duplek|02|Maribor|7
108|Ruše|02|Ruše|7
169|Miklavž na Dravskem polju|02|Maribor|6.9
175|Prevalje|03|Ravne na Koroškem|6.8
045|Kidričevo|02|Ptuj|6.6
144|Zreče|04|Slovenske Konjice|6.4
173|Polzela|04|Žalec|6.3
101|Radlje ob Dravi|03|Radlje ob Dravi|6.2
091|Pivka|10|Postojna|6.2
078|Moravske Toplice|01|Murska Sobota|5.8
097|Puconci|01|Murska Sobota|5.8
151|Braslovče|04|Žalec|5.6
135|Videm|02|Ptuj|5.6
174|Prebold|04|Žalec|5.2
100|Radenci|01|Gornja Radgona|5.1
055|Kungota|02|Pesnica|4.8
076|Mislinja|03|Slovenj Gradec|4.6
193|Žužemberk|07|Novo mesto|4.6
178|Selnica ob Dravi|02|Ruše|4.5
200|Poljčane|02|Slovenska Bistrica|4.5
127|Štore|04|Celje|4.4
171|Oplotnica|02|Slovenska Bistrica|4.1
115|Starše|02|Maribor|4.1
079|Mozirje|04|Mozirje|4.1
099|Radeče|06|Laško|4.1
010|Tišina|01|Murska Sobota|4
015|Črenšovci|01|Lendava|4
028|Gorišnica|02|Ptuj|4
069|Majšperk|02|Ptuj|4
168|Markovci|02|Ptuj|4
203|Straža|07|Novo mesto|3.9
159|Hajdina|02|Ptuj|3.9
065|Loška dolina|10|Cerknica|3.8
109|Semič|07|Črnomelj|3.8
166|Križevci|01|Ljutomer|3.5
195|Apače|01|Gornja Radgona|3.5
157|Dolenjske Toplice|07|Novo mesto|3.5
092|Podčetrtek|04|Šmarje pri Jelšah|3.5
074|Mežica|03|Ravne na Koroškem|3.5
081|Muta|03|Radlje ob Dravi|3.4
206|Šmarješke Toplice|07|Novo mesto|3.4
016|Črna na Koroškem|03|Ravne na Koroškem|3.3
121|Škocjan|07|Novo mesto|3.3
125|Šmartno ob Paki|04|Velenje|3.3
132|Turnišče|01|Lendava|3.2
105|Rogašovci|01|Murska Sobota|3.1
107|Rogatec|04|Šmarje pri Jelšah|3.1
170|Mirna Peč|07|Novo mesto|3
199|Mokronog - Trebelno|07|Trebnje|3
051|Kozje|04|Šmarje pri Jelšah|3
167|Lovrenc na Pohorju|02|Ruše|3
211|Šentrupert|07|Trebnje|2.9
024|Dornava|02|Ptuj|2.9
116|Sveti Jurij ob Ščavnici|01|Gornja Radgona|2.8
141|Vuzenica|03|Radlje ob Dravi|2.7
189|Vransko|04|Žalec|2.7
018|Destrnik|02|Ptuj|2.6
148|Benedikt|02|Lenart|2.6
030|Gornji Grad|04|Mozirje|2.6
062|Ljubno|04|Mozirje|2.6
083|Nazarje|04|Mozirje|2.6
212|Mirna|07|Trebnje|2.6
042|Juršinci|02|Ptuj|2.4
197|Kostanjevica na Krki|06|Krško|2.4
093|Podvelka|03|Radlje ob Dravi|2.3
181|Sveta Ana|02|Lenart|2.3
196|Cirkulane|02|Ptuj|2.3
209|Rečica ob Savinji|04|Mozirje|2.3
137|Vitanje|04|Slovenske Konjice|2.2
155|Dobrna|04|Celje|2.2
179|Sodražica|07|Ribnica|2.2
153|Cerkvenjak|02|Lenart|2.1
198|Makole|02|Slovenska Bistrica|2.1
204|Sveta Trojica v Slovenskih goricah|02|Lenart|2.1
210|Sveti Jurij v Slovenskih goricah|02|Lenart|2.1
031|Gornji Petrovci|01|Murska Sobota|2
158|Grad|01|Murska Sobota|2
202|Središče ob Dravi|02|Ormož|2
205|Sveti Tomaž|02|Ormož|2
066|Loški Potok|07|Ribnica|1.8
152|Cankova|01|Murska Sobota|1.8
172|Podlehnik|02|Ptuj|1.8
184|Tabor|04|Žalec|1.7
047|Kobilje|01|Lendava|0.5
056|Kuzma|01|Murska Sobota|1.6
086|Odranci|01|Lendava|1.6
150|Bloke|10|Cerknica|1.6
143|Zavrč|02|Ptuj|1.5
067|Luče|04|Mozirje|1.5
187|Velika Polana|01|Lendava|1.4
185|Trnovska vas|02|Ptuj|1.4
033|Šalovci|01|Murska Sobota|1.3
156|Dobrovnik|01|Lendava|1.3
188|Veržej|01|Ljutomer|1.3
149|Bistrica ob Sotli|06|Šmarje pri Jelšah|1.3
191|Žetale|02|Ptuj|1.3
182|Sveti Andraž v Slovenskih goricah|02|Ptuj|1.2
176|Razkrižje|01|Ljutomer|1.2
177|Ribnica na Pohorju|03|Radlje ob Dravi|1.1
154|Dobje|04|Šentjur|1
165|Kostel|07|Kočevje|0.6
180|Solčava|04|Mozirje|0.5
088|Osilnica|07|Kočevje|0.4
161|Hodoš|01|Murska Sobota|0.4
"""


def table():
    rows = []
    for line in TABLE.strip().splitlines():
        code, name, stat, ue, pop = line.split("|")
        rows.append({"code": code, "name": name, "stat": stat, "ue": ue, "pop": float(pop),
                     "region": 0 if stat in WEST else 1})
    assert len(rows) == 212 and len({r["code"] for r in rows}) == 212
    assert sum(1 for r in rows if r["region"] == 0) == 64
    return rows
