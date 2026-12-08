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
    Click  id=-robot_bibtex_export
    Click  css=button[formaction="/generate_bibtex"]
    Get Url  *=  /generate_bibtex
    Get Text  h2  ==  BibTeX document
    Get Element Count  css=.code code  ==  1
    ${bibtex}=  Get Text  css=.code code
    Should Start With  ${bibtex}  @article{robot_bibtex_export,

Generated BibTeX has valid structure and reference content
    [Teardown]  Remove References  robot_bibtex_export
    Add Article For Export
    Click  id=-robot_bibtex_export
    Click  css=button[formaction="/generate_bibtex"]
    ${bibtex}=  Get Text  css=.code code
    ${bibtex}=  Strip String  ${bibtex}
    Should Start With  ${bibtex}  @article{robot_bibtex_export,
    Should Contain  ${bibtex}  author = {Ada Lovelace},
    Should Contain  ${bibtex}  title = {Notes on Computing},
    Should Contain  ${bibtex}  journal = {Robot Journal},
    Should Contain  ${bibtex}  year = {2025},
    Should End With  ${bibtex}  }

Generate BibTeX includes only selected references
    [Teardown]  Remove References  robot_bibtex_a  robot_bibtex_b  robot_bibtex_c
    Add Article  robot_bibtex_a  Author A  Title A  Journal A  2021
    Add Article  robot_bibtex_b  Author B  Title B  Journal B  2022
    Add Article  robot_bibtex_c  Author C  Title C  Journal C  2023
    Check Checkbox  id=-robot_bibtex_a
    Check Checkbox  id=-robot_bibtex_c
    Click  css=button[formaction="/generate_bibtex"]
    Get Url  *=  /generate_bibtex
    Get Text  h2  ==  BibTeX document
    ${bibtex}=  Get Text  css=.code code
    Should Contain  ${bibtex}  @article{robot_bibtex_a,
    Should Contain  ${bibtex}  @article{robot_bibtex_c,
    Should Not Contain  ${bibtex}  robot_bibtex_b

Generate BibTeX via select all includes all references
    [Teardown]  Remove References  robot_bibtex_all1  robot_bibtex_all2
    Add Article  robot_bibtex_all1  Author One  Title One  Journal One  2021
    Add Article  robot_bibtex_all2  Author Two  Title Two  Journal Two  2022
    Check Checkbox  id=select-all
    Click  css=button[formaction="/generate_bibtex"]
    ${bibtex}=  Get Text  css=.code code
    Should Contain  ${bibtex}  @article{robot_bibtex_all1,
    Should Contain  ${bibtex}  @article{robot_bibtex_all2,

Generate BibTeX with none selected still includes all references
    [Teardown]  Remove References  robot_bibtex_a  robot_bibtex_b
    Add Article  robot_bibtex_a  Author A  Title A  Journal A  2021
    Add Article  robot_bibtex_b  Author B  Title B  Journal B  2022
    Click  css=button[formaction="/generate_bibtex"]
    Get Url  *=  /generate_bibtex
    Get Text  h2  ==  BibTeX document
    ${bibtex}=  Get Text  css=.code code
    Should Contain  ${bibtex}  @article{robot_bibtex_a,
    Should Contain  ${bibtex}  @article{robot_bibtex_b,

Delete Selected removes only selected references
    [Teardown]  Remove References  robot_del_keep  robot_del1  robot_del2
    Add Article  robot_del_keep  Keep Author  Keep Title  Keep Journal  2020
    Add Article  robot_del1  Delete One  Delete Title  Delete Journal  2021
    Add Article  robot_del2  Delete Two  Delete Title  Delete Journal  2022
    Check Checkbox  id=-robot_del1
    Check Checkbox  id=-robot_del2
    Handle Future Dialogs  action=accept
    Click  id=delete-selected-button
    ${body}=  Get Text  body
    Should Contain  ${body}  Keep Title
    Should Not Contain  ${body}  Delete One
    Should Not Contain  ${body}  Delete Two

Delete Selected is hidden when none selected
    [Teardown]  Remove References  robot_del_state
    Add Article  robot_del_state  State Author  State Title  State Journal  2020
    Get Element Count  css=#delete-selected-button:visible  ==  0
    Check Checkbox  id=-robot_del_state
    Get Element Count  css=#delete-selected-button:visible  ==  1
    Uncheck Checkbox  id=-robot_del_state
    Get Element Count  css=#delete-selected-button:visible  ==  0   

Select All checks every reference checkbox
    [Teardown]  Remove References  robot_select1  robot_select2
    Add Article  robot_select1  Select One  Select Title  Select Journal  2021
    Add Article  robot_select2  Select Two  Select Title  Select Journal  2022
    Get Element Count  css=.references .reference input[type='checkbox']:checked  ==  0
    ${checkbox_count}=  Get Element Count  css=.references .reference input[type='checkbox']
    Check Checkbox  id=select-all
    ${checked_count}=  Get Element Count  css=.references .reference input[type='checkbox']:checked
    Should Be Equal As Integers  ${checked_count}  ${checkbox_count}
    Uncheck Checkbox  id=select-all
    Get Element Count  css=.references .reference input[type='checkbox']:checked  ==  0

Uncheck reference clears Select All
    [Teardown]  Remove References  robot_select1  robot_select2
    Add Article  robot_select1  Select One  Select Title  Select Journal  2021
    Add Article  robot_select2  Select Two  Select Title  Select Journal  2022
    ${checkbox_count}=  Get Element Count  css=.references .reference input[type='checkbox']
    Check Checkbox  id=select-all
    ${checked_count}=  Get Element Count  css=.references .reference input[type='checkbox']:checked
    Should Be Equal As Integers  ${checked_count}  ${checkbox_count}
    Uncheck Checkbox  id=-robot_select1
    Get Element Count  css=input[id="-robot_select1"]:checked  ==  0
    Get Element Count  css=input[id="-robot_select2"]:checked  ==  1
    Get Element Count  css=#select-all:checked  ==  0

*** Keywords ***
Add Article For Export
    Fill Text  [name=key]  robot_bibtex_export
    Fill Text  [name=author]  Ada Lovelace
    Fill Text  [name=title]  Notes on Computing
    Fill Text  [name=journal]  Robot Journal
    Fill Text  [name=year]  2025
    Click  id=submit

Add Article
    [Arguments]  ${key}  ${author}  ${title}  ${journal}  ${year}
    Fill Text  [name=key]  ${key}
    Fill Text  [name=author]  ${author}
    Fill Text  [name=title]  ${title}
    Fill Text  [name=journal]  ${journal}
    Fill Text  [name=year]  ${year}
    Click  id=submit
