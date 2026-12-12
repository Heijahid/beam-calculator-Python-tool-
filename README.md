# Beam Calculator

Python tool for a **simply supported beam**: calculates support reactions and draws the **Shear Force Diagram (SFD)** and **Bending Moment Diagram (BMD)** for point loads and UDLs.

![Example](examples/example1.png)

## Features
- Any number of point loads and uniformly distributed loads (UDL)
- Support reactions, maximum bending moment and its location
- SFD and BMD plot (matplotlib)
- Unit tests checked against hand formulas (PL/4, wL²/8)

## Install
```bash
pip install -r requirements.txt
```

## Usage
```python
from beam import Beam, plot

beam = Beam(length=6)                                  # m
beam.add_point_load(position=2, magnitude=20)          # kN
beam.add_udl(start=0, end=6, intensity=10)             # kN/m

print(beam.reactions())    # (R_A, R_B)
print(beam.max_moment())   # (x, M)
plot(beam, filename="result.png")
```
Run the example: `python examples/example1.py`
Run the tests: `pytest`

## Sign convention
Loads downward positive. Sagging moment positive (BMD is drawn on the tension side).

## Roadmap
- [ ] Cantilever beam
- [ ] Overhanging beam
- [ ] Triangular (varying) loads
- [ ] Deflection (EI)

## Contributing
Issues and pull requests are welcome.

## License
MIT
