def seed(conn):
    with conn.cursor() as cursor:
        cursor.executemany(
            """INSERT INTO art_boards (code,work_title,curvature_mm)
               VALUES (%s,%s,%s) ON CONFLICT (code) DO NOTHING""", [
                ("BOARD-N1", "River sketch", 0.72), ("BOARD-N2", "Junior color study", 0.81),
                ("BOARD-N3", "Autumn mural layout", 1.40), ("BOARD-N4", "Graphite courtyard", 0.74),
            ],
        )
        cursor.executemany(
            "INSERT INTO hook_patterns (code,span_mm) VALUES (%s,%s) ON CONFLICT (code) DO NOTHING",
            [("HOOK-49", 49), ("HOOK-50", 50), ("HOOK-54", 54)],
        )
        conn.execute(
            """INSERT INTO art_rows (code,wing,slot_count,target_gap_mm,gap_tolerance_mm)
               VALUES ('ROW-HALL2','North youth gallery',2,3,0.35)
               ON CONFLICT (code) DO NOTHING""",
        )
        samples = [
            ("flush", 48, 0.70, 0.12), ("flush", 50, 0.85, 0.18), ("flush", 49, 0.65, 0.20),
            ("offset", 54, 1.30, 0.65), ("offset", 55, 1.45, 0.75), ("offset", 53, 1.35, 0.70),
            ("hold", 63, 2.70, 1.90), ("hold", 64, 2.80, 2.20), ("hold", 62, 2.55, 2.10),
        ]
        cursor.executemany(
            """INSERT INTO yardstick_examples (ref,category,hook_span_mm,curvature_mm,eccentricity_mm)
               VALUES (%s,%s,%s,%s,%s) ON CONFLICT (ref) DO NOTHING""",
            [(f"STICK-{i+1}", *sample) for i, sample in enumerate(samples)],
        )
