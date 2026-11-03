# start

Before you can start you need to login into harbor with: `docker login harbor.mantarias.com`

It will ask for your credentials type those in

This step is one time only unless you use `docker logout harbor.mantarias.com`

## command
```
docker run --rm `
  -e JOB_URL="https://json.link/LBbMDfxkqO.json" `
  -e RESULT_ENDPOINT="https://webhook.site/42540737-3420-42a0-9606-e735c1f1bdea" `
  harbor.mantarias.com/sudoku:1.0
```

## links
https://webhook.site/

https://json.link/