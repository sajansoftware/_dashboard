"""Curated candidate universe of small-cap biotech-adjacent tickers.

This is a seed list compiled at build time. The live yfinance filter
(price 1-20, free float < 20M) decides which tickers actually surface in
the dashboard on any given day. Add or remove tickers freely - any
ticker yfinance cannot resolve is silently skipped.

Knowledge cutoff Jan 2026, so some symbols may have been delisted,
reverse-split, or renamed since. That's fine; they'll just drop out.
"""

# Folder name (under Biotechnology/) -> candidate tickers
UNIVERSE: dict[str, list[str]] = {
    # Drug developers, vaccine plays, gene therapy, diagnostics.
    # Largest pool; most low-float runners live here.
    "Red_Medical_Pharmaceutical": [
        "APLT", "OCGN", "INMB", "ONCY", "SLNO", "FENC", "CRMD", "CYCC",
        "KZIA", "SNGX", "TENX", "TIVC", "MNPR", "PHIO", "EVAX", "GRTS",
        "CRBP", "NRBO", "MIST", "ATAI", "NUWE", "KPRX", "BNGO", "TKNO",
        "INM",  "VINC", "HEPA", "ATXI", "ABOS", "VYNE", "ZYME", "XBIO",
        "VBIV", "SRRA", "ONVO", "RGC",  "LIPO", "GMVD", "PRTG", "CRDF",
        "ELAB", "CYTH", "CGEM", "ANIX", "BCDA", "BCRX", "BFRI", "BIVI",
        "BPTH", "BTAI", "CLRB", "CMRX", "CNTB", "CTSO", "CYTO", "DRRX",
        "DRUG", "ENSC", "EYEN", "FBIO", "FBRX", "GLSI", "GOVX", "HOTH",
        "IMNN", "INAB", "INMD", "IPA",  "JAGX", "KALA", "LXRX", "MDXG",
        "MRNS", "NVCT", "ONCT", "PALI", "PETV", "PRTA", "RNAZ", "SLDB",
        "SNOA", "SVRA", "TLSA", "TRIB", "VRPX", "WINT", "XCUR",
    ],
    # Crop biotech, GMOs, bio-pesticides, animal health.
    "Green_Agricultural": [
        "AGRI", "AGFY", "ICCC", "BIOX", "LOOP", "AVO", "EDBL", "MITQ",
    ],
    # Industrial enzymes, bioplastics, biofuels.
    "White_Industrial": [
        "GEVO", "CDXS", "DNMR", "AMRS", "ENVB", "ORGN",
    ],
    # Marine/aquatic biotech.
    "Blue_Marine": [
        "AQB",
    ],
    # Bioremediation, waste, environmental microbiology.
    "Grey_Environmental": [
        "LOOP", "BIOX",
    ],
    # Fermentation, nutraceuticals, food-tech, biofortification.
    "Yellow_Food_Nutrition": [
        "LFMD", "ICCC", "CDXC", "BRFH", "NEPH", "PW",
    ],
    # Computational biology / drug-discovery software / AI-bio.
    "Gold_Bioinformatics": [
        "ABSI", "RCM", "RNAZ", "TKNO", "CDXS",
    ],
}


def all_tickers() -> list[str]:
    """Flatten the universe to a deduplicated list of tickers."""
    seen: dict[str, None] = {}
    for tickers in UNIVERSE.values():
        for t in tickers:
            seen.setdefault(t, None)
    return list(seen.keys())
