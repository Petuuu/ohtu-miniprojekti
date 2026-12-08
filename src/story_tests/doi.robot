*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${HOME_URL}

*** Test Cases ***
Add DOI reference from mocked metadata
    [Teardown]  Remove References  robot_doi_mock
    Set Mock DOI Preview  robot_doi_mock
    Click  id=submit
    Get Text  body  *=  Mocked DOI Article
    Get Text  body  *=  10.48550/arXiv.2406.14491

Adding DOI with an existing key displays an error
    [Teardown]  Remove References  robot_doi_duplicate
    Add Existing Reference  robot_doi_duplicate
    Set Mock DOI Preview  robot_doi_duplicate
    Click  id=submit
    Get Text  css=.flash  ==  key was already taken

*** Keywords ***
Set Mock DOI Preview
    [Arguments]  ${key}
    ${page}=  Catenate  SEPARATOR=\n
    ...  <h2>DOI metadata</h2>
    ...  <p>Mocked DOI Article</p>
    ...  <form action="/doi/add" method="post">
    ...  <input type="hidden" name="doi" value="10.48550/arXiv.2406.14491">
    ...  <input type="hidden" name="entry_type" value="article">
    ...  <input type="hidden" name="author" value="Ada Lovelace">
    ...  <input type="hidden" name="title" value="Mocked DOI Article">
    ...  <input type="hidden" name="journal" value="Offline Test Journal">
    ...  <input type="hidden" name="year" value="2024">
    ...  <input type="text" name="key" required>
    ...  <button type="submit" id="submit">Add</button>
    ...  </form>
    Evaluate JavaScript  ${None}
    ...  (html) => document.body.innerHTML = html
    ...  arg=${page}
    Fill Text  [name=key]  ${key}

Add Existing Reference
    [Arguments]  ${key}
    Fill Text  [name=key]  ${key}
    Fill Text  [name=author]  Ada Lovelace
    Fill Text  [name=title]  Existing reference
    Fill Text  [name=journal]  Offline Test Journal
    Fill Text  [name=year]  2024
    Click  id=submit
