*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${HOME_URL}

*** Variables ***
${AUTHOR}   Kapteeni
${JOURNAL}  HS
${YEAR}     2025

*** Test Cases ***
After starting main page loads normally
    Get Title  ==  Pooki's Underpaid Reference Manager

After adding a reference it shows on the main page
    [Teardown]  Remove References  woke
    Add Reference
    ...    key=woke
    ...    title=KRHK: Johtamisen haasteet modernissa yhteiskunnassa
    Get Text  body  *=  Kapteeni
    
After deleting a reference it disappears from the main page
    [Teardown]  Remove References  delete_this
    Add Reference  key=delete_this  title=Delete Me
    Handle Future Dialogs  action=accept
    Click  css=[data-testid="delete-delete_this"]
    ${body}=  Get Text  body
    Should Not Contain  ${body}  Delete Me

After switching reference type in dropdown the field changes according to it
    Select Options By    id=entry_type    value    misc
    ${fields}=  Get Text  id=required-fields
    Should Contain  ${fields}  Citation key
    Should Not Contain  ${fields}  Author

    Click  text=Optional fields
    ${optional_fields}=  Get Text  id=optional-fields
    Should Contain  ${optional_fields}  How published
    Should Not Contain  ${optional_fields}  Address
    Click  text=Other fields
    ${other_fields}=  Get Text  id=other-fields
    Should Contain  ${other_fields}  Address

    Select Options By    id=entry_type    value    article
    ${fields}=  Get Text  id=required-fields
    Should Contain  ${fields}  Citation key
    Should Contain  ${fields}  Author
    Should Not Contain  ${fields}  Chapter
    ${optional_fields}=  Get Text  id=optional-fields
    Should Contain  ${optional_fields}  Volume
    Should Not Contain  ${optional_fields}  Address
    ${other_fields}=  Get Text  id=other-fields
    Should Contain  ${other_fields}  Address

*** Keywords ***
Add Reference
    [Arguments]    ${key}    ${title}
    ...            ${author}=${AUTHOR}
    ...            ${journal}=${JOURNAL}
    ...            ${year}=${YEAR}
    Fill Field    key      ${key}
    Fill Field    author   ${author}
    Fill Field    title    ${title}
    Fill Field    journal  ${journal}
    Fill Field    year     ${year}
    Click  id=submit

Fill field
    [Arguments]  ${field_name}  ${field_text}
    Fill Text  [name=${field_name}]  ${field_text}


