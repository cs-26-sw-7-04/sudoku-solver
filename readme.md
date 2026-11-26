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

## Make new image

```
docker login harbor.mantarias.com

docker build --platform linux/amd64 -t sudoku:1.3 .

docker tag sudoku:1.3 \
  harbor.mantarias.com/library/sudoku:1.3

docker push harbor.mantarias.com/library/sudoku:1.3
```


Run stress test : ``` uv run locust -f stress_test.py --headless -u 5 -r 1 -t 1s ```