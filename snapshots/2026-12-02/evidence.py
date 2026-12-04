def assess_source_metadata(source_name="", publication_date="", url="", author_or_org=""):
    fields = {"source_name": bool(source_name.strip()), "publication_date": bool(publication_date.strip()),
              "url": bool(url.strip()), "author_or_org": bool(author_or_org.strip())}
    count = sum(fields.values())
    return {"fields": fields, "completeness": f"{count}/4",
            "percent": round(count * 25),
            "note": "Completeness only; does not establish accuracy or credibility."}
