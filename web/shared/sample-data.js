// INVENTED data for building and testing. Never show it as real. Same shape as contracts.md.
// Made from mocks/ by P4. Do not edit.
NK.sample = {
 "sites": [
  {
   "drap_id": 9001,
   "slug": "sample-a",
   "label": "Sample City A",
   "city": "Sample City A",
   "state": "Sample State",
   "lat": 26.9,
   "lon": 75.8,
   "precision": "site",
   "status": "On-Going",
   "legacy_t": 500000,
   "remediated_t": 450000,
   "area_acres": 20,
   "reclaimed_acres": 15,
   "height_m": 8,
   "verdict": "consistent",
   "reason": "No check disagrees, and the land check supports the claim.",
   "decided_by": [
    "land"
   ],
   "has_satellite": true,
   "checks": {
    "records": "consistent",
    "physics": "consistent",
    "land": "consistent",
    "activity": "consistent",
    "height": "not_run"
   }
  },
  {
   "drap_id": 9002,
   "slug": "sample-b",
   "label": "Sample City B",
   "city": "Sample City B",
   "state": "Sample State",
   "lat": 21.1,
   "lon": 79.0,
   "precision": "site",
   "status": "On-Going",
   "legacy_t": 900000,
   "remediated_t": 880000,
   "area_acres": 5,
   "reclaimed_acres": 1,
   "height_m": 6,
   "verdict": "inconsistent",
   "reason": "The official figures do not fit together: see Records and Physics.",
   "decided_by": [
    "records",
    "physics"
   ],
   "has_satellite": true,
   "checks": {
    "records": "inconsistent",
    "physics": "inconsistent",
    "land": "cannot_tell",
    "activity": "not_run",
    "height": "not_run"
   }
  },
  {
   "drap_id": 9003,
   "slug": "sample-c",
   "label": "Sample City C",
   "city": "Sample City C",
   "state": "Sample State",
   "lat": 13.0,
   "lon": 77.6,
   "precision": "city",
   "status": "On-Going",
   "legacy_t": 300000,
   "remediated_t": 90000,
   "area_acres": 25,
   "reclaimed_acres": 6,
   "height_m": 5,
   "verdict": "cannot_tell",
   "reason": "Nothing disagrees, but no satellite check was run, so we cannot confirm the claim.",
   "decided_by": [],
   "has_satellite": false,
   "checks": {
    "records": "consistent",
    "physics": "consistent",
    "land": "not_run",
    "activity": "not_run",
    "height": "not_run"
   }
  },
  {
   "drap_id": 9004,
   "slug": "sample-d",
   "label": "Sample City D",
   "city": "Sample City D",
   "state": "Sample State",
   "lat": 23.2,
   "lon": 87.0,
   "precision": "city",
   "status": "On-Going",
   "legacy_t": 60000,
   "remediated_t": 0,
   "area_acres": null,
   "reclaimed_acres": null,
   "height_m": null,
   "verdict": "cannot_tell",
   "reason": "The official record is missing the area and the height.",
   "decided_by": [],
   "has_satellite": false,
   "checks": {
    "records": "cannot_tell",
    "physics": "cannot_tell",
    "land": "not_run",
    "activity": "not_run",
    "height": "not_run"
   }
  }
 ],
 "totals": {
  "sites": 4,
  "consistent": 1,
  "inconsistent": 1,
  "cannot_tell": 2
 },
 "details": {
  "sample-a": {
   "schema_version": 1,
   "is_sample": true,
   "drap_id": 9001,
   "slug": "sample-a",
   "label": "Sample City A",
   "city": "Sample City A",
   "state": "Sample State",
   "lat": 26.9,
   "lon": 75.8,
   "precision": "site",
   "status": "On-Going",
   "legacy_t": 500000,
   "remediated_t": 450000,
   "area_acres": 20,
   "reclaimed_acres": 15,
   "height_m": 8,
   "verdict": "consistent",
   "reason": "No check disagrees, and the land check supports the claim.",
   "decided_by": [
    "land"
   ],
   "site_name": "Sample City A dumpsite",
   "address": "Sample address",
   "snapshot_date": "2026-12-17",
   "last_update": "2026-11-30",
   "start_year": 2022,
   "logged_out_t": 20000,
   "fresh_in_t": 0,
   "checks": [
    {
     "id": "records",
     "code": "T1",
     "name": "Records",
     "question": "Do the official papers agree?",
     "result": "consistent",
     "headline": "Waste cleared (90%) and land reclaimed (75%) do not contradict each other.",
     "findings": [
      {
       "level": "ok",
       "text": "Waste cleared (90%) and land reclaimed (75%) do not contradict each other.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "physics",
     "code": "T2",
     "name": "Physics",
     "question": "Is the claim physically possible?",
     "result": "consistent",
     "headline": "The recorded waste could fit: it needs at least 0.77 t per cubic metre.",
     "findings": [
      {
       "level": "ok",
       "text": "The recorded waste could fit: it needs at least 0.77 t per cubic metre.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "land",
     "code": "T3",
     "name": "Land",
     "question": "Does it still look like open dump?",
     "result": "consistent",
     "headline": "Waste surface fell from 18 to 4 acres.",
     "findings": [
      {
       "level": "ok",
       "text": "Waste surface fell from 18 to 4 acres.",
       "could_be": [],
       "numbers": {
        "from_acres": 18,
        "to_acres": 4,
        "error_acres": 2
       },
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "activity",
     "code": "T4",
     "name": "Activity",
     "question": "Is the ground being worked?",
     "result": "consistent",
     "headline": "The ground kept changing during the period with logged work.",
     "findings": [
      {
       "level": "ok",
       "text": "The ground kept changing during the period with logged work.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "height",
     "code": "T5",
     "name": "Height",
     "question": "Did the mound get lower?",
     "result": "not_run",
     "headline": "Not run: no laser pass crosses this site.",
     "findings": [
      {
       "level": "info",
       "text": "Not run: no laser pass crosses this site.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    }
   ],
   "outline": {
    "type": "Polygon",
    "coordinates": [
     [
      [
       75.79599999999999,
       26.895999999999997
      ],
      [
       75.804,
       26.895999999999997
      ],
      [
       75.804,
       26.904
      ],
      [
       75.79599999999999,
       26.904
      ],
      [
       75.79599999999999,
       26.895999999999997
      ]
     ]
    ]
   },
   "outline_source": "Sample outline",
   "image_bounds": [
    75.792,
    26.894,
    75.80799999999999,
    26.906
   ],
   "years": [
    {
     "season": "2018-19",
     "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%238a7f70%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202018-19%3C/text%3E%3C/svg%3E",
     "dates": [
      "2018-12-05",
      "2019-01-14"
     ],
     "waste_acres": 18,
     "waste_acres_low": 16,
     "waste_acres_high": 20
    },
    {
     "season": "2026-27",
     "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%235f8f5c%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202026-27%3C/text%3E%3C/svg%3E",
     "dates": [
      "2026-11-02",
      "2026-12-01"
     ],
     "waste_acres": 4,
     "waste_acres_low": 3,
     "waste_acres_high": 5
    }
   ],
   "height_passes": [],
   "story": null,
   "neighbours": null,
   "sources": [
    {
     "title": "Sample source",
     "url": "https://example.com/",
     "accessed": "2026-12-17"
    }
   ]
  },
  "sample-b": {
   "schema_version": 1,
   "is_sample": true,
   "drap_id": 9002,
   "slug": "sample-b",
   "label": "Sample City B",
   "city": "Sample City B",
   "state": "Sample State",
   "lat": 21.1,
   "lon": 79.0,
   "precision": "site",
   "status": "On-Going",
   "legacy_t": 900000,
   "remediated_t": 880000,
   "area_acres": 5,
   "reclaimed_acres": 1,
   "height_m": 6,
   "verdict": "inconsistent",
   "reason": "The official figures do not fit together: see Records and Physics.",
   "decided_by": [
    "records",
    "physics"
   ],
   "site_name": "Sample City B dumpsite",
   "address": "Sample address",
   "snapshot_date": "2026-12-17",
   "last_update": "2026-11-30",
   "start_year": 2022,
   "logged_out_t": 20000,
   "fresh_in_t": 0,
   "checks": [
    {
     "id": "records",
     "code": "T1",
     "name": "Records",
     "question": "Do the official papers agree?",
     "result": "inconsistent",
     "headline": "98% of the waste is recorded as cleared, but only 1 of 5 acres (20%) as reclaimed.",
     "findings": [
      {
       "level": "bad",
       "text": "98% of the waste is recorded as cleared, but only 1 of 5 acres (20%) as reclaimed.",
       "could_be": [
        "Part of the plot never held waste",
        "The reclaimed-area field was not updated"
       ],
       "numbers": {
        "cleared_pct": 97.8,
        "reclaimed_pct": 20
       },
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "physics",
     "code": "T2",
     "name": "Physics",
     "question": "Is the claim physically possible?",
     "result": "inconsistent",
     "headline": "9.00 lakh t on 5 acres at 6 m needs waste of at least 7.4 t per cubic metre. Solid rock is about 2.65.",
     "findings": [
      {
       "level": "bad",
       "text": "9.00 lakh t on 5 acres at 6 m needs waste of at least 7.4 t per cubic metre. Solid rock is about 2.65.",
       "could_be": [
        "Waste buried below ground level",
        "The area was recorded for the remaining part only"
       ],
       "numbers": {
        "implied_density": 7.41
       },
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "land",
     "code": "T3",
     "name": "Land",
     "question": "Does it still look like open dump?",
     "result": "cannot_tell",
     "headline": "The ground is bare in both years. Bare ground is not proof of waste.",
     "findings": [
      {
       "level": "warn",
       "text": "The ground is bare in both years. Bare ground is not proof of waste.",
       "could_be": [
        "The cleared land has not been planted yet"
       ],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "activity",
     "code": "T4",
     "name": "Activity",
     "question": "Is the ground being worked?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "height",
     "code": "T5",
     "name": "Height",
     "question": "Did the mound get lower?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    }
   ],
   "outline": {
    "type": "Polygon",
    "coordinates": [
     [
      [
       78.996,
       21.096
      ],
      [
       79.004,
       21.096
      ],
      [
       79.004,
       21.104000000000003
      ],
      [
       78.996,
       21.104000000000003
      ],
      [
       78.996,
       21.096
      ]
     ]
    ]
   },
   "outline_source": "Sample outline",
   "image_bounds": [
    78.992,
    21.094,
    79.008,
    21.106
   ],
   "years": [
    {
     "season": "2018-19",
     "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%238a7f70%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202018-19%3C/text%3E%3C/svg%3E",
     "dates": [
      "2018-12-05",
      "2019-01-14"
     ],
     "waste_acres": 5,
     "waste_acres_low": 4,
     "waste_acres_high": 5
    },
    {
     "season": "2026-27",
     "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%235f8f5c%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202026-27%3C/text%3E%3C/svg%3E",
     "dates": [
      "2026-11-02",
      "2026-12-01"
     ],
     "waste_acres": 4.5,
     "waste_acres_low": 4,
     "waste_acres_high": 5
    }
   ],
   "height_passes": [],
   "story": null,
   "neighbours": null,
   "sources": [
    {
     "title": "Sample source",
     "url": "https://example.com/",
     "accessed": "2026-12-17"
    }
   ]
  },
  "sample-c": {
   "schema_version": 1,
   "is_sample": true,
   "drap_id": 9003,
   "slug": "sample-c",
   "label": "Sample City C",
   "city": "Sample City C",
   "state": "Sample State",
   "lat": 13.0,
   "lon": 77.6,
   "precision": "city",
   "status": "On-Going",
   "legacy_t": 300000,
   "remediated_t": 90000,
   "area_acres": 25,
   "reclaimed_acres": 6,
   "height_m": 5,
   "verdict": "cannot_tell",
   "reason": "Nothing disagrees, but no satellite check was run, so we cannot confirm the claim.",
   "decided_by": [],
   "site_name": "Sample City C dumpsite",
   "address": "Sample address",
   "snapshot_date": "2026-12-17",
   "last_update": "2026-11-30",
   "start_year": 2022,
   "logged_out_t": 20000,
   "fresh_in_t": 0,
   "checks": [
    {
     "id": "records",
     "code": "T1",
     "name": "Records",
     "question": "Do the official papers agree?",
     "result": "consistent",
     "headline": "Waste cleared (30%) and land reclaimed (24%) do not contradict each other.",
     "findings": [
      {
       "level": "ok",
       "text": "Waste cleared (30%) and land reclaimed (24%) do not contradict each other.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "physics",
     "code": "T2",
     "name": "Physics",
     "question": "Is the claim physically possible?",
     "result": "consistent",
     "headline": "The recorded waste could fit: it needs at least 0.59 t per cubic metre.",
     "findings": [
      {
       "level": "ok",
       "text": "The recorded waste could fit: it needs at least 0.59 t per cubic metre.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "land",
     "code": "T3",
     "name": "Land",
     "question": "Does it still look like open dump?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "activity",
     "code": "T4",
     "name": "Activity",
     "question": "Is the ground being worked?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "height",
     "code": "T5",
     "name": "Height",
     "question": "Did the mound get lower?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    }
   ],
   "outline": null,
   "outline_source": null,
   "image_bounds": null,
   "years": [],
   "height_passes": [],
   "story": null,
   "neighbours": null,
   "sources": [
    {
     "title": "Sample source",
     "url": "https://example.com/",
     "accessed": "2026-12-17"
    }
   ]
  },
  "sample-d": {
   "schema_version": 1,
   "is_sample": true,
   "drap_id": 9004,
   "slug": "sample-d",
   "label": "Sample City D",
   "city": "Sample City D",
   "state": "Sample State",
   "lat": 23.2,
   "lon": 87.0,
   "precision": "city",
   "status": "On-Going",
   "legacy_t": 60000,
   "remediated_t": 0,
   "area_acres": null,
   "reclaimed_acres": null,
   "height_m": null,
   "verdict": "cannot_tell",
   "reason": "The official record is missing the area and the height.",
   "decided_by": [],
   "site_name": "Sample City D dumpsite",
   "address": "Sample address",
   "snapshot_date": "2026-12-17",
   "last_update": "2026-11-30",
   "start_year": 2022,
   "logged_out_t": 0,
   "fresh_in_t": 0,
   "checks": [
    {
     "id": "records",
     "code": "T1",
     "name": "Records",
     "question": "Do the official papers agree?",
     "result": "cannot_tell",
     "headline": "No update for 140 days although the work is listed as 'On-Going'.",
     "findings": [
      {
       "level": "warn",
       "text": "No update for 140 days although the work is listed as 'On-Going'.",
       "could_be": [
        "Work paused",
        "Operator stopped reporting"
       ],
       "numbers": {
        "days": 140
       },
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "physics",
     "code": "T2",
     "name": "Physics",
     "question": "Is the claim physically possible?",
     "result": "cannot_tell",
     "headline": "Area or height is missing, so the fit test cannot run.",
     "findings": [
      {
       "level": "info",
       "text": "Area or height is missing, so the fit test cannot run.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "land",
     "code": "T3",
     "name": "Land",
     "question": "Does it still look like open dump?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "activity",
     "code": "T4",
     "name": "Activity",
     "question": "Is the ground being worked?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    },
    {
     "id": "height",
     "code": "T5",
     "name": "Height",
     "question": "Did the mound get lower?",
     "result": "not_run",
     "headline": "Not run for this site: we have no mapped outline yet.",
     "findings": [
      {
       "level": "info",
       "text": "Not run for this site: we have no mapped outline yet.",
       "could_be": [],
       "numbers": {},
       "source": "Sample source",
       "source_url": null
      }
     ]
    }
   ],
   "outline": null,
   "outline_source": null,
   "image_bounds": null,
   "years": [],
   "height_passes": [],
   "story": null,
   "neighbours": null,
   "sources": [
    {
     "title": "Sample source",
     "url": "https://example.com/",
     "accessed": "2026-12-17"
    }
   ]
  }
 },
 "years": [
  {
   "season": "2018-19",
   "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%238a7f70%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202018-19%3C/text%3E%3C/svg%3E",
   "dates": [
    "2018-12-05",
    "2019-01-14"
   ],
   "waste_acres": 18,
   "waste_acres_low": 16,
   "waste_acres_high": 20
  },
  {
   "season": "2021-22",
   "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%237f8466%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202021-22%3C/text%3E%3C/svg%3E",
   "dates": [
    "2021-12-11"
   ],
   "waste_acres": 13,
   "waste_acres_low": 11,
   "waste_acres_high": 15
  },
  {
   "season": "2024-25",
   "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%23718a62%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202024-25%3C/text%3E%3C/svg%3E",
   "dates": [
    "2024-12-20"
   ],
   "waste_acres": null,
   "waste_acres_low": null,
   "waste_acres_high": null
  },
  {
   "season": "2026-27",
   "image": "data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27640%27%20height%3D%27480%27%3E%3Crect%20width%3D%27640%27%20height%3D%27480%27%20fill%3D%27%235f8f5c%27/%3E%3Crect%20x%3D%27160%27%20y%3D%27120%27%20width%3D%27320%27%20height%3D%27240%27%20fill%3D%27none%27%20stroke%3D%27white%27%20stroke-width%3D%274%27/%3E%3Ctext%20x%3D%2720%27%20y%3D%2744%27%20font-size%3D%2728%27%20font-family%3D%27sans-serif%27%20fill%3D%27white%27%3ESAMPLE%20IMAGE%202026-27%3C/text%3E%3C/svg%3E",
   "dates": [
    "2026-11-02",
    "2026-12-01"
   ],
   "waste_acres": 4,
   "waste_acres_low": 3,
   "waste_acres_high": 5
  }
 ],
 "height_pass": {
  "date": "2026-08-19",
  "points_on_site": 14,
  "change_m": -8,
  "noise_m": 1.7,
  "weak": false,
  "profile": [
   {
    "distance_m": 0,
    "old_m": 200,
    "new_m": 200,
    "on_site": false
   },
   {
    "distance_m": 20,
    "old_m": 201,
    "new_m": 201,
    "on_site": false
   },
   {
    "distance_m": 40,
    "old_m": 206,
    "new_m": 203,
    "on_site": true
   },
   {
    "distance_m": 60,
    "old_m": 214,
    "new_m": 206,
    "on_site": true
   },
   {
    "distance_m": 80,
    "old_m": 221,
    "new_m": 209,
    "on_site": true
   },
   {
    "distance_m": 100,
    "old_m": 224,
    "new_m": 210,
    "on_site": true
   },
   {
    "distance_m": 120,
    "old_m": 222,
    "new_m": 209,
    "on_site": true
   },
   {
    "distance_m": 140,
    "old_m": 215,
    "new_m": 207,
    "on_site": true
   },
   {
    "distance_m": 160,
    "old_m": 207,
    "new_m": 204,
    "on_site": true
   },
   {
    "distance_m": 180,
    "old_m": 202,
    "new_m": 201,
    "on_site": false
   },
   {
    "distance_m": 200,
    "old_m": 200,
    "new_m": 200,
    "on_site": false
   },
   {
    "distance_m": 220,
    "old_m": 200,
    "new_m": 200,
    "on_site": false
   }
  ]
 },
 "model_card": {
  "schema_version": 1,
  "is_sample": true,
  "model": "Sample model",
  "validation": "leave one whole site out",
  "sites": 20,
  "pixels": 100000,
  "auc_unseen_sites": 0.9,
  "auc_bare_soil_index": 0.75,
  "precision": 0.8,
  "recall": 0.7,
  "gate": "passed",
  "per_site": [],
  "known_limits": [
   "Bare construction land can look like dump surface",
   "It sees the surface only"
  ]
 }
};
