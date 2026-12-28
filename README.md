# Chandra Udyog — Website & Fabrication Tools

Public repository of **Chandra Udyog, Bhilai (Chhattisgarh)** — a structural
steel fabrication and supply firm operating since 2014, maintained by
**Prince Lodha** (partner).

- Website: https://chandraudyog-bhilai.netlify.app
- Enquiries: chandraudyogbhilai@gmail.com
- Works: Village Aklordih, Hathkhoj, Bhilai, Durg, Chhattisgarh 490026
- Capacity: 800–1,000 MT/month of structural fabrication and dispatch
- ISO 9001:2015

## What is in this repository

### `tools/steel_weight_calculator.py`

A small, dependency-free Python tool for theoretical steel weights of the
sections a fabrication shop handles every day:

- plates
- round bars
- rectangular / square hollow sections (RHS/SHS)
- circular hollow sections / pipes (CHS)
- equal and unequal angles

Examples:

```bash
python3 tools/steel_weight_calculator.py plate --length 6 --width 1500 --thickness 12
python3 tools/steel_weight_calculator.py rhs --length 6 --height 100 --width 50 --thickness 4 --qty 20
python3 tools/steel_weight_calculator.py chs --length 6 --diameter 114.3 --thickness 4
python3 tools/steel_weight_calculator.py angle --length 6 --leg1 50 --leg2 50 --thickness 6
```

Run the tests:

```bash
python3 tools/test_steel_weight_calculator.py
```

Weights are theoretical (density 7,850 kg/m³, sharp-corner approximation
where noted) and meant for estimation, material planning and dispatch
checks. Always verify against the applicable standard and mill test
certificate before billing.

### `tools/packing_list_generator.py`

Turns a simple CSV of fabricated items (mark, description, qty,
unit_weight_kg, with optional length/width/height and remarks) into a
checked packing list with line weights, total pieces and total dispatch
weight in kg and tonnes, as Markdown or CSV:

```
python3 tools/packing_list_generator.py items.csv --title "Load 1"
python3 tools/packing_list_generator.py items.csv --format csv -o packing.csv
python3 tools/test_packing_list_generator.py
```

Weights are taken as supplied in the input; verify unit weights against
the drawing or weighbridge slip before dispatch or billing.

### `docs/`

Working notes on fabrication documentation practice — dimension and paint
inspection reports, packing lists and dispatch paperwork — written from
real shop-floor use.

## Roadmap

- ISMB / ISMC / ISHB section table lookup (IS 808)
- Paint DFT record sheet generator
- Hindi/English bilingual documentation templates for small fabrication shops

## Contributing

Issues and pull requests are welcome, especially corrections to section
data and additional section types used in Indian structural fabrication.

## License

MIT — see [LICENSE](LICENSE).
