# start

Before you can start you need to login into harbor with: `docker login harbor.mantarias.com`

It will ask for your credentials type those in

This step is one time only unless you use `docker logout harbor.mantarias.com`

## command
```
docker run --rm -e JOB_URL="https://json.link/hAVcEb9kS4.json" -e RESULT_ENDPOINT="https://webhook.site/1fde4ff9-794e-4497-bc2b-c00c69981714" harbor.mantarias.com/library/sudoku:1.0
```

## links
https://webhook.site/

https://json.link/