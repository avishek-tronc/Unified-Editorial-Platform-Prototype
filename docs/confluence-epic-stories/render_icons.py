import cairosvg, sys, json, subprocess
N, OUT = sys.argv[1], sys.argv[2]
A = N + "/aws-icons/icons/architecture-service/"
aws = {"apigw":"AmazonAPIGateway","cognito":"AmazonCognito","s3":"AmazonSimpleStorageService","sqs":"AmazonSimpleQueueService",
 "eventbridge":"AmazonEventBridge","bedrock":"AmazonBedrock","aurora":"AmazonAurora","ecs":"AmazonElasticContainerService",
 "ecr":"AmazonElasticContainerRegistry","ec2":"AmazonEC2","cloudwatch":"AmazonCloudWatch","xray":"AWSXRay","kms":"AWSKeyManagementService",
 "secrets":"AWSSecretsManager","sns":"AmazonSimpleNotificationService","elb":"ElasticLoadBalancing","cloudtrail":"AWSCloudTrail",
 "iam":"AWSIdentityandAccessManagement","privatelink":"AWSPrivateLink"}
for k,s in aws.items():
    cairosvg.svg2png(url=A+s+".svg", write_to=f"{OUT}/UEP-POC-aws-{k}.png", output_width=96, output_height=96)
for slug in ["react","fastapi","python","terraform","docker","postgresql","opentelemetry","pytest","nginx","githubactions","anthropic","pydantic","sqlalchemy"]:
    try: svg=open(N+f"/simple-icons/icons/{slug}.svg").read()
    except FileNotFoundError: print("missing",slug); continue
    hexc=subprocess.check_output(["node","-e",f"const s=require('{N}/simple-icons');const k=Object.keys(s).find(k=>s[k]&&s[k].slug==='{slug}');console.log(k?s[k].hex:'333333')"]).decode().strip()
    svg=svg.replace("<svg ",f'<svg fill="#{hexc}" ',1)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/UEP-POC-si-{slug}.png", output_width=96, output_height=96)
print("done")
