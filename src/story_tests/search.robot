*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${HOME_URL}

*** Test Cases ***
Front page offers reference search
    Get Text  body  *=  Search by key or title

Search results exclude unrelated references
    [Teardown]  Remove Search Test References
    Add Reference  key=robot_story_search_match  title=RobotSearchMatchReference
    Add Reference  key=robot_story_search_unrelated  title=UnrelatedRobotReference
    Fill Text  [name=search]  RobotSearchMatchReference
    Click  css=form[action="/search"] button
    ${body}=  Get Text  body
    Should Contain  ${body}  RobotSearchMatchReference
    Should Not Contain  ${body}  UnrelatedRobotReference

Search with no matches displays message
    Fill Text  [name=search]  NoMatchingRobotSearchReference
    Click  css=form[action="/search"] button
    ${message}=  Get Text  css=p
    Should Be Equal  ${message}  No references matched search.

*** Keywords ***
Add Reference
    [Arguments]    ${key}    ${title}
    Fill Field    key      ${key}
    Fill Field    title    ${title}
    Click  id=submit

Remove Search Test References
    Go To  ${HOME_URL}
    FOR  ${key}  IN  robot_story_search_match  robot_story_search_unrelated
        ${count}=  Get Element Count  css=[data-testid="delete-${key}"]
        IF  ${count} > 0
            Handle Future Dialogs  action=accept
            Click  css=[data-testid="delete-${key}"]
        END
    END

Fill Field
    [Arguments]  ${field_name}  ${field_text}
    Fill Text  [name=${field_name}]  ${field_text}
