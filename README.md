# Orrery engineering activity and delivery review

Start in [Part 4](Part4/README.md). The local walkthrough creates its own PostgreSQL cluster, synthetic sessions and Git history. It needs no credentials or private checkout.

    cd Part4
    python -m pip install -r requirements.txt
    python scenario.py --check
    python scenario.py

Use Python 3.13 and put Git and PostgreSQL 16 utilities on PATH. Open http://127.0.0.1:5188/ after startup.

| Directory | Contents |
| --- | --- |
| Part1 | Original insurance case design changes and diagram generator. Run draw_model.py to regenerate the team model. The supplied source blueprint is excluded. |
| Part2 | Logical schema, tests and metadata extractor. The project switched to software delivery tracking in this phase. |
| Part3 | Physical design, benchmark and model training. The fitted pipeline and inference profiles live in Part4. |
| Part4 | Integrated app, transaction checks, activity collector and offline scenario. |

Apply each schema to a separate empty database. Part4 sets up its own schema automatically. The historical Part2 extractor aggregates each log separately. Part4 deduplicates events across files. Keep local exports private.
