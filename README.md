# 404: Movie Recommendations

<!-- Fill in every section by the milestone (Thu Dec 10). The plan (what, which data, who does
     what) should be here by Fri Dec 4. Delete these comments when you're done. -->

## What it does
Search movies; "people who liked this also liked".
Enter a few ratings and get recommendations.


## How to start it

```
uv sync
python main.py (optionally --test to run smaller api/backend tests)
```

## The data

<!-- Where it comes from (link), its licence, how big it is, and how to get it if it's not in
     the repository (large files don't belong in git: add a download script instead). -->
Download link for dataset: https://files.grouplens.org/datasets/movielens/ml-latest-small.zip

### What the data reflects, and what it doesn't

<!-- Who collected it, and why? What's missing (years, regions, people, values)? What can your
     app NOT tell you? If there is a model: how good is it, compared with which baseline? -->

## Team

| Member | GitHub | Main work packages |
|---|---|---|
|Henri|DataTrashHenri|Project structure, tests|
|Philip|PhilPL21|Frontend html/css/js|
|Amelie|HuckleBerryFinn550|API backend using FastAPI|
|Maximilian|maxwotschke|Model training, Data analysis|

The work packages are on the Project board of this repository. How we work: see
[WORKFLOW.md](WORKFLOW.md).
