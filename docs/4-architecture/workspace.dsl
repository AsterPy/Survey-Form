workspace "SurveyForm" "Web platform for creating online surveys, collecting validated responses, and reviewing results." {

    model {
        respondent = person "Respondent" "Fills out open surveys, saves drafts, submits or withdraws responses"
        formCreator = person "Form Creator" "Creates and publishes surveys and reviews submitted responses"

        surveyForm = softwareSystem "SurveyForm" "Manages surveys, validates responses against business rules, and tracks response lifecycles" {
            webApp = container "Web App" "Provides browser UI for creating surveys, filling drafts, submitting, and reviewing responses" "HTML, JavaScript" "Browser"
            api = container "API" "Enforces business rules (BR-1..BR-5), runs the Response state machine, and calls Email Service" "Python"
            database = container "Database" "Stores surveys, questions, responses, and answers" "SQLite" "Database"
        }

        emailService = softwareSystem "Email Service" "Delivers submission confirmation emails to respondents" "External"

        respondent -> webApp "Fills out, submits, and withdraws responses using"
        formCreator -> webApp "Creates surveys and reviews responses using"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> emailService "Sends confirmation emails via" "HTTPS"
    }

    views {
        systemContext surveyForm "context" {
            include *
            autolayout tb
        }
        container surveyForm "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
