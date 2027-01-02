from __future__ import annotations

import os

from pipeline.editorial_review_hardening import install as install_editorial_review_hardening
from pipeline.news_resolution import install as install_news_resolution
from pipeline.refinement_hardening import install as install_refinement_hardening
from pipeline.runtime_hardening import install as install_runtime_hardening
from pipeline.writer_hardening import install as install_writer_hardening


def main() -> None:
    base = install_runtime_hardening()
    base = install_news_resolution(base)
    base = install_editorial_review_hardening(base)
    base = install_writer_hardening(base)
    base = install_refinement_hardening(base)
    if os.getenv("NEWS_ADL_ROOT"):
        from pipeline.adl import Discovery

        base = Discovery(os.environ["NEWS_ADL_ROOT"]).install(base)
    base.main()


if __name__ == "__main__":
    main()
