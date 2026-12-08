"""Run the whole analysis and regenerate every chart in figures/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
import part1_demand, part2_baseload, part3_lcoe, part4_gap  # noqa: E402

if __name__ == "__main__":
    for part in (part1_demand, part2_baseload, part3_lcoe, part4_gap):
        print(f"\n=== {part.__name__} ===")
        result = part.run()
        print(result)
    print("\nCharts saved to figures/")
