# project2-scientific-processor
This is implementation of a scientific data processing Lambda function using Python and AWS SAM with S3 integration.

## Project structure
This project contains source code and supporting files for a serverless application that you can deploy with the AWS Serverless Application Model (AWS SAM) command line interface (CLI). It includes the following files and folders:

- `src/api` - Code for the application's Lambda function.
- `events` - Invocation events that you can use to invoke the function.
- `tests/unit` - Unit tests for the application code.
- `tests/integration` - Integration tests for the API.
- `template.yaml` - A template that defines the application's AWS resources.
- `env.json` - A file with environment variables' values for local invocation.
- `buildspec.yml` - A template that defines the application's build process.
- `tests/testspec.yml` - A template that defines the API's test process (both unit and integration testing).

## Prerequisites
- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-getting-started.html): `aws --version` (Use 2.x)
- [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-install.html): `sam --version`
- [Python 3.9+](https://www.python.org/downloads/)

This application provides scientific data processing capabilities with AWS S3 integration. The Lambda function supports:

- **Scientific Computing**: Statistical analysis, normalization, and percentile calculations using NumPy
- **S3 Operations**: Read-only S3 bucket and object operations (list buckets, list objects, get metadata)
- **Health Checks**: System status and version information

## Functionality

The application supports the following operations via direct Lambda invocation:

### Health Check
```json
{"operation_type": "health"}
```
Returns system status, NumPy version, and Python version.

### Data Processing
```json
{
  "operation_type": "process",
  "data": [1, 2, 3, 4, 5],
  "operation": "stats"
}
```

**Available operations:**
- `stats`: Basic statistics (mean, median, std, min, max, sum)
- `normalize`: Z-score normalization
- `percentiles`: Calculate percentiles (25th, 50th, 75th, 90th, 95th)

### S3 Operations
```json
{"operation_type": "s3_list_buckets"}
```
```json
{"operation_type": "s3_list_objects", "bucket": "my-bucket"}
```
```json
{"operation_type": "s3_get_object", "bucket": "my-bucket", "key": "my-object"}
```

## Manually deploy the sample application

This project is set up like a standard Python project.
You may need manually create a virtualenv:

```
$ python3 -m venv .venv
```

After the init process completes and the virtualenv is created, you can use the following
step to activate your virtualenv.

```
$ source .venv/bin/activate
```

Once the virtualenv is activated, you can install the required dependencies.

```
$ python3 -m pip install --upgrade pip
$ pip install -U wheel setuptools
$ pip install -r requirements.txt
$ pip install -r ./tests/requirements.txt
```

To build and deploy your application for the first time, run the following in your shell:

```bash
sam build --use-container
sam deploy --guided
```

The first command will build the source of your application. The second command will package and deploy your application to AWS, with a series of prompts:

* **Stack Name**: The name of the stack to deploy to CloudFormation. This should be unique to your account and region, and a good starting point would be something matching your project name.
* **AWS Region**: The AWS region you want to deploy your app to.
* **Confirm changes before deploy**: If set to yes, any change sets will be shown to you before execution for manual review. If set to no, the AWS SAM CLI will automatically deploy application changes.
* **Allow SAM CLI IAM role creation**: Many AWS SAM templates, including this example, create AWS IAM roles required for the AWS Lambda function(s) included to access AWS services. By default, these are scoped down to minimum required permissions. To deploy an AWS CloudFormation stack which creates or modifies IAM roles, the `CAPABILITY_IAM` value for `capabilities` must be provided. If permission isn't provided through this prompt, to deploy this example you must explicitly pass `--capabilities CAPABILITY_IAM` to the `sam deploy` command.
* **Save arguments to samconfig.toml**: If set to yes, your choices will be saved to a configuration file inside the project, so that in the future you can just re-run `sam deploy` without parameters to deploy changes to your application.

The Lambda function ARN will be displayed in the outputs when the deployment is complete.

## Use the AWS SAM CLI to build and test locally

Build your application by using the `sam build` command.

```bash
my-application$ sam build --use-container
```

The AWS SAM CLI installs dependencies that are defined in `requirements.txt`, creates a deployment package, and saves it in the `.aws-sam/build` folder.

Test a single function by invoking it directly with a test event. An event is a JSON document that represents the input that the function receives from the event source. Test events are included in the `events` folder in this project.

Run functions locally and invoke them with the `sam local invoke` command.

```bash
my-application$ sam local invoke ScientificProcessorFunction --event events/health.json --env-vars env.json
my-application$ sam local invoke ScientificProcessorFunction --event events/stats.json --env-vars env.json
my-application$ sam local invoke ScientificProcessorFunction --event events/s3-buckets.json --env-vars env.json
```

## Fetch, tail, and filter Lambda function logs
To simplify troubleshooting, the AWS SAM CLI has a command called `sam logs`. `sam logs` lets you fetch logs that are generated by your Lambda function from the command line. In addition to printing the logs on the terminal, this command has several nifty features to help you quickly find the bug.

***NOTE:** This command works for all Lambda functions, not just the ones you deploy using AWS SAM.*

```bash
my-application$ sam logs -n ScientificProcessorFunction --stack-name sam-app --tail
```

***NOTE:** This uses the logical name of the function within the stack. This is the correct name to use when searching logs inside an AWS Lambda function within a CloudFormation stack, even if the deployed function name varies due to CloudFormation's unique resource name generation.*

You can find more information and examples about filtering Lambda function logs in the [AWS SAM CLI documentation](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-logging.html).

## Unit tests
Unit tests are defined in the `tests/unit` folder in this project. Use `pip` to install the ./tests/requirements.txt and run unit tests.

```bash
my-application$ pip install -r ./tests/requirements.txt
my-application$ python -m pytest tests/unit -v
```

## Dependencies

- `numpy==1.21.6`: Scientific computing library for statistical operations
- `boto3`: AWS SDK for Python (available in Lambda runtime)

**IAM Permissions**: The Lambda function requires S3 read-only permissions:
- `s3:ListAllMyBuckets`
- `s3:ListBucket`
- `s3:GetObject`
- `s3:GetObjectVersion`
- `s3:HeadObject`

**Deployment Size**: ~55MB (well under Lambda 250MB limit)

## Cleanup

To delete the sample application that you created, use the AWS CLI:

```bash
aws cloudformation delete-stack --stack-name <your-stack-name>
```
