# AIGC Human-Judgment Dataset Explorer

Search, filter and compare the datasets reviewed in the survey *Human-Centric Evaluation of AI-Generated Visual Content: A Systematic Survey* (Ibrahim, Sendjasni, Larabi).

## Run

    pip install -r requirements.txt
    streamlit run Home.py

## Data

`data/datasets.json` is generated from the survey's records. Do not edit it by hand: in the survey repository, run

    python3 tools/export_tool_data.py

after any change to the records, so that the explorer and the paper always agree.

Datasets released after the survey's search period (`tables/post_survey.json` in the survey repository) are listed in Search, marked *(new)*. They are not yet coded against the reporting checklist and are excluded from the survey's statistics and the home-page charts.

Deep link to a dataset: `.../Search?dataset=<name>`.

## Authors
    - **Ahmed Ibrahim**, CNRS XLIM UMR 7252, Univ. de Poitiers, France
    - **Dr. Abderrezzaq Sendjasni**, CNRS XLIM UMR 7252, Univ. de Poitiers, France
    - **Prof. Mohamed-Chaker Larabi**, CNRS XLIM UMR 7252, Univ. de Poitiers, France
    
## License

This project is licensed under the MIT License, see the [LICENSE](LICENSE) file for details.

## TODOs

- Contact address and issue tracker in `pages/4_Contribute.py`.
