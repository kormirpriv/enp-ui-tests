# eno-ui-tests 
## This repository contains automated frontend tests for ACTNx.

### Tests are scheduled to run everday atm 2 AM CET. 
#####  It is possible to run them manually from GH actions.

### To run locally
1. Install all depenndecies and libraries:
  > pip install -r requirements.txt
2. Install playwright:
  > playwright install
3. Run command:
  > pytest -q --env=True --username= --password= --url=https://test.actnx.enru.io/ tests\

###### You have to pass correct username and password in order to login
It is possible to run only selected tests:
>  pytest -q --env=True --username= --password= --url=https://test.actnx.enru.io/ -k selected_test tests\selected_directory

#### Some tests use visual assertions. Screenshots used for such assertions are in __snapshots__ directories. 
In order to update such screenshots, you need to run specific test that use such screenshots with flag
> --update-snapshots 

GH actions run on Linux, so those screenshots must be taken on linux or on WSL.
