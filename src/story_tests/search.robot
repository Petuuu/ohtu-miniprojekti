*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${HOME_URL}

*** Variables ***
${AUTHOR}   Search Test Author
${JOURNAL}  Search Test Journal
${YEAR}     2025

*** Test Cases ***
Search returns matching references
    [Teardown]  Remove References  robot_search_expected_one  robot_search_expected_two
    Add Reference  robot_search_expected_one  SearchExpectedMarker first
    Add Reference  robot_search_expected_two  SearchExpectedMarker second
    Fill Text  [name=search]  SearchExpectedMarker
    Click  css=form[action="/search"] button[type=submit]
    ${results}=  Get Text  css=.references
    Should Contain  ${results}  SearchExpectedMarker first
    Should Contain  ${results}  SearchExpectedMarker second

Search does not return unrelated references
    [Teardown]  Remove References  robot_search_extra_match  robot_search_extra_unrelated
    Add Reference  robot_search_extra_match  UniqueSearchTarget
    Add Reference  robot_search_extra_unrelated  UnrelatedSearchResult
    Fill Text  [name=search]  UniqueSearchTarget
    Click  css=form[action="/search"] button[type=submit]
    ${results}=  Get Text  css=.references
    ${result_count}=  Get Element Count  css=.references article
    Should Contain  ${results}  UniqueSearchTarget
    Should Not Contain  ${results}  UnrelatedSearchResult
    Should Be Equal As Integers  ${result_count}  1

Invalid year range shows a validation message
    Click  text=Filters
    Fill Text  [name=min_year]  2020
    Fill Text  [name=max_year]  2000
    Click  css=form[action="/search"] button[type=submit]
    ${message}=  Get Text  css=.flash
    Should Be Equal  ${message}  Minimum year must not exceed maximum year

Reference type filter supports selecting and clearing all
    Click  text=Filters
    Click  css=.type-dropdown > summary
    ${type_count}=  Get Element Count  css=input[name="types"]
    ${selected_count}=  Get Element Count  css=input[name="types"]:checked
    Should Be Equal As Integers  ${selected_count}  ${type_count}
    Click  id=clear-all-types
    ${selected_count}=  Get Element Count  css=input[name="types"]:checked
    Should Be Equal As Integers  ${selected_count}  0
    Click  id=select-all-types
    ${selected_count}=  Get Element Count  css=input[name="types"]:checked
    Should Be Equal As Integers  ${selected_count}  ${type_count}
    Click  id=type-article
    ${selected_count}=  Get Element Count  css=input[name="types"]:checked
    Should Be True  ${selected_count} < ${type_count}
    Click  id=choose-type-filter
    ${dropdown_open}=  Get Element Count  css=.type-dropdown[open]
    Should Be Equal As Integers  ${dropdown_open}  0
    ${selected_after_choose}=  Get Element Count  css=input[name="types"]:checked
    Should Be Equal As Integers  ${selected_after_choose}  ${selected_count}

Reference type dropdown closes when clicking outside
    Click  text=Filters
    Click  css=.type-dropdown > summary
    ${dropdown_open}=  Get Element Count  css=.type-dropdown[open]
    Should Be Equal As Integers  ${dropdown_open}  1
    Click  text=Search references
    ${dropdown_open}=  Get Element Count  css=.type-dropdown[open]
    Should Be Equal As Integers  ${dropdown_open}  0

Reset filters returns to the home page after searching
    ${reset_button_count}=  Get Element Count  id=reset-filters
    Should Be Equal As Integers  ${reset_button_count}  0
    ${filters_open}=  Get Element Count  css=form[action="/search"] > details[open]
    Should Be Equal As Integers  ${filters_open}  0
    Click  css=form[action="/search"] button[type=submit]
    ${filters_open}=  Get Element Count  css=form[action="/search"] > details[open]
    Should Be Equal As Integers  ${filters_open}  1
    ${reset_button_count}=  Get Element Count  id=reset-filters
    Should Be Equal As Integers  ${reset_button_count}  1
    ${reset_button_states}=  Get Element States  id=reset-filters
    Should Contain  ${reset_button_states}  visible
    Click  id=reset-filters
    ${url}=  Get Url
    Should Be Equal  ${url}  ${HOME_URL}/
    ${filters_open}=  Get Element Count  css=form[action="/search"] > details[open]
    Should Be Equal As Integers  ${filters_open}  0

*** Keywords ***
Add Reference
    [Arguments]    ${key}    ${title}
    Fill Field    key      ${key}
    Fill Field    author   ${AUTHOR}
    Fill Field    title    ${title}
    Fill Field    journal  ${JOURNAL}
    Fill Field    year     ${YEAR}
    Click  id=submit

Fill Field
    [Arguments]  ${field_name}  ${field_text}
    Fill Text  [name=${field_name}]  ${field_text}
