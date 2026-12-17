# Lichess puzzle bazasından (CC0) tətbiq üçün seçmə tapmacalar hazırlayır
import csv, io, json, random, sys, zstandard
random.seed(42)
# mövzu -> [(min reytinq, max reytinq, say), ...]
PLAN = {
 'mateIn1': [(400,800,120),(800,1100,120),(1100,1400,100)],
 'mateIn2': [(700,1100,100),(1100,1400,120),(1400,1800,100)],
 'mateIn3': [(1100,1500,50),(1500,1900,50)],
 'fork': [(500,900,60),(900,1300,70),(1300,1700,60)],
 'pin': [(500,900,50),(900,1300,60),(1300,1700,50)],
 'skewer': [(500,1000,50),(1000,1500,50)],
 'hangingPiece': [(400,800,70),(800,1200,70)],
 'discoveredAttack': [(700,1200,50),(1200,1700,50)],
 'backRankMate': [(500,1000,40),(1000,1500,40)],
 'promotion': [(600,1100,40),(1100,1600,40)],
}
res = {k: [[] for _ in v] for k, v in PLAN.items()}
seen = {k: [0]*len(v) for k, v in PLAN.items()}
dctx = zstandard.ZstdDecompressor()
with open(sys.argv[1], 'rb') as fh, dctx.stream_reader(fh) as rd:
    for row in csv.DictReader(io.TextIOWrapper(rd, encoding='utf-8')):
        try:
            r = int(row['Rating']); pop = int(row['Popularity']); n = int(row['NbPlays']); dev = int(row['RatingDeviation'])
        except ValueError:
            continue
        if pop < 85 or n < 300 or dev > 90:
            continue
        th = row['Themes'].split()
        mv = row['Moves'].split()
        for k, bands in PLAN.items():
            if k not in th:
                continue
            if k.startswith('mateIn') is False and any(t.startswith('mateIn') for t in th) and k not in ('backRankMate',):
                continue  # taktika mövzularında mat tapmacalarını ayrı saxla
            for i, (lo, hi, cnt) in enumerate(bands):
                if lo <= r < hi:
                    seen[k][i] += 1
                    item = [row['PuzzleId'], row['FEN'], ' '.join(mv), r, [t for t in th if t in PLAN or t in ('endgame','middlegame','opening','short','long','sacrifice','defensiveMove','attraction','deflection','doubleCheck','smotheredMate','anastasiaMate','arabianMate','hookMate')]]
                    L = res[k][i]
                    if len(L) < cnt:
                        L.append(item)
                    else:
                        j = random.randrange(seen[k][i])
                        if j < cnt:
                            L[j] = item
out = {k: sorted([p for b in v for p in b], key=lambda p: p[3]) for k, v in res.items()}
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)
print({k: len(v) for k, v in out.items()})
