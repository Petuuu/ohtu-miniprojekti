*** Settings ***
Library  String
Resource  resource.robot
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Go To  ${HOME_URL}

*** Test Cases ***
Generate BibTeX opens export page with code block
    [Teardown]  Remove References  robot_bibtex_export
    Add Article For Export
    Click  id=robot_bibtex_export
    Click  css=button[formaction="/generate_bibtex"]
    Get Url  *=  /generate_bibtex
    Get Text  h2  ==  BibTeX document
    Get Element Count  css=.code code  ==  1
    ${bibtex}=  Get Text  css=.code code
    Should Start With  ${bibtex}  @article{robot_bibtex_export,

Generated BibTeX has valid structure and reference content
    [Teardown]  Remove References  robot_bibtex_export
    Add Article For Export
    Click  id=robot_bibtex_export
    Click  css=button[formaction="/generate_bibtex"]
    ${bibtex}=  Get Text  css=.code code
    ${bibtex}=  Strip String  ${bibtex}
    Should Start With  ${bibtex}  @article{robot_bibtex_export,
    Should Contain  ${bibtex}  author = {Ada Lovelace},
    Should Contain  ${bibtex}  title = {Notes on Computing},
    Should Contain  ${bibtex}  journal = {Robot Journal},
    Should Contain  ${bibtex}  year = {2025},
    Should End With  ${bibtex}  }

*** Keywords ***
Add Article For Export
    Fill Text  [name=key]  robot_bibtex_export
    Fill Text  [name=author]  Ada Lovelace
    Fill Text  [name=title]  Notes on Computing
    Fill Text  [name=journal]  Robot Journal
    Fill Text  [name=year]  2025
    Click  id=submit
