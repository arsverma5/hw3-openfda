# HW3 - FDA Adverse Events MongoDB Analysis
DS4300: Large-Scale Storage and Retrieval

## Dataset
1,000 adverse event reports from the FDA Adverse Event Reporting System (FAERS)
via the openFDA public API.

## Setup
pip install requests pymongo matplotlib

Start MongoDB:
brew services start mongodb-community

Import data:
mongoimport --db fda_db --collection adverse_events --file data/fda_adverse_events.json --jsonArray

## Run
python fetch_data.py       # pull data from openFDA API
python mongo/api.py        # run PyMongo API + generate visualization