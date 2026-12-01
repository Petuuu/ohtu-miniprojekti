*** Settings ***
Library  Browser

*** Variables ***
${SERVER}     localhost:5001
${DELAY}      500ms
${HOME_URL}   http://${SERVER}
${RESET_URL}  http://${SERVER}/reset_db
${BROWSER}    chromium
${HEADLESS}   false

*** Keywords ***
Open And Configure Browser
    IF  $HEADLESS == 'true'
        New Browser  browser=${BROWSER}  headless=True
    ELSE
        New Browser  browser=${BROWSER}  headless=False  slowMo=${DELAY}
    END
    New Context
    New Page  about:blank

Remove References
    [Arguments]  @{keys}
    Go To  ${HOME_URL}
    FOR  ${key}  IN  @{keys}
        ${count}=  Get Element Count  css=[data-testid="delete-${key}"]
        IF  ${count} > 0
            Handle Future Dialogs  action=accept
            Click  css=[data-testid="delete-${key}"]
        END
    END
