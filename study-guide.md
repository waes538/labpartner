# Lab Study Guide: Automation with AWS CloudFormation

**Estimated time:** about 45 minutes  
**Purpose:** Practice deploying a CloudFormation stack, updating it to add resources, and deleting the stack when finished. This guide explains the lab; it does not deploy or operate resources for you.

CloudFormation describes infrastructure in a YAML or JSON template and manages the resulting resources as a **stack**. Instead of following manual, potentially inconsistent deployment steps, you describe the desired resources and let CloudFormation create, update, and remove them.

> **Region reminder:** Keep the lab’s Region unchanged. The Region affects where resources are deployed and which AMIs and parameter values are available.

## Lab workflow at a glance

The lab starts the temporary environment, deploys the base network, adds an S3 bucket and EC2 instance through template updates, then removes the stack and ends the lab session.

```mermaid
flowchart TD
    A[Start Lab] --> B{Lab status ready?}
    B -- No --> B
    B -- Yes --> C[Open AWS console; keep assigned Region]
    C --> D[Review task1.yaml]
    D --> E[Create stack Lab]
    E --> F{CREATE_COMPLETE?}
    F -- No --> G[Inspect Events and resolve errors]
    G --> E
    F -- Yes --> H[Add S3 bucket to Resources]
    H --> I[Update stack; review preview]
    I --> J{UPDATE_COMPLETE?}
    J -- No --> G
    J -- Yes --> K[Add SSM AMI parameter and EC2 instance]
    K --> L[Update stack; review preview]
    L --> M{UPDATE_COMPLETE?}
    M -- No --> G
    M -- Yes --> N[Delete stack Lab]
    N --> O{Stack deleted?}
    O -- No --> P[Inspect deletion Events; address blocker]
    P --> N
    O -- Yes --> Q[End Lab in lab platform]
```

## Architecture: resources as the template evolves

The exact networking resources depend on the supplied `task1.yaml`. The lab describes a VPC, subnet, and security group, then adds a bucket and an instance. The diagram shows the key relationship: the EC2 instance is associated with the specified subnet and security group; the S3 bucket is another stack resource and is not placed inside the VPC.

```mermaid
flowchart LR
    T[CloudFormation template] --> CF[CloudFormation stack: Lab]

    subgraph VPC["VPC created by task1.yaml"]
        SUBNET[PublicSubnet]
        SG[AppSecurityGroup]
        EC2[EC2 App Server<br/>t3.micro]
        SUBNET -->|SubnetId: !Ref PublicSubnet| EC2
        SG -->|SecurityGroupIds: !Ref AppSecurityGroup| EC2
    end

    CF --> VPC
    CF --> S3[S3 bucket<br/>AWS::S3::Bucket]
    CF --> EC2

    SSM[Systems Manager public AMI parameter] -->|resolves ImageId| EC2
```

**Reading the diagram:** `!Ref` connects a resource property to another resource’s logical ID or to a parameter. CloudFormation resolves the references while creating or updating the stack.

---

## Key concepts

- **Template:** YAML or JSON description of the desired infrastructure. YAML indentation and list syntax are significant.
- **Stack:** A group of resources CloudFormation manages as one unit.
- **Logical ID:** The identifier used inside the template, such as `AppServer`. It is distinct from the AWS-generated physical resource ID.
- **Parameters:** Inputs supplied at stack creation or update. The lab uses CIDR parameters and later an AMI parameter.
- **Resources:** The infrastructure CloudFormation creates or manages. Every resource has a logical ID and a resource type.
- **Outputs:** Selected values exposed by the stack, such as a security-group ID.
- **`!Ref`:** A CloudFormation intrinsic function that refers to a parameter or resource.
- **Change preview:** A summary of proposed additions, modifications, replacements, or removals. Use it to catch unintended changes before confirming an update.

## Start the lab and open the AWS console

### Objective

Launch the temporary lab environment and open its authenticated AWS console.

### Console / lab-platform steps

1. Click **Start Lab**.
2. Wait until the panel says **Lab status: ready**, then close the panel.
3. Click **AWS** to open the AWS Management Console. If the tab is blocked, allow pop-ups and try again.
4. Keep the assigned Region unchanged.

### CLI alternative

There is **no AWS CLI equivalent** for the platform’s Start Lab or AWS-console login controls. The platform provides those actions. After the lab is ready and credentials are available, CLI commands can manage the AWS resources as shown below.

### Verify

The lab platform reports **ready**, and the AWS console is open in the expected account and Region.

---

## Task 1: Deploy the initial stack

### Objective

Use the supplied `task1.yaml` to create the initial CloudFormation stack, including its defined VPC and security group.

### What the template sections mean

- **`Parameters`** accept values that can be used elsewhere in the template. The supplied template asks for VPC and subnet CIDR ranges and provides defaults.
- **`Resources`** defines the infrastructure, including the VPC and security group (and other network resources present in the supplied file).
- **`Outputs`** exposes selected values, such as the VPC’s default security group.

CloudFormation determines resource creation order from dependencies. For example, a subnet that references a VPC must be created after the VPC.

### Console steps

1. Download `task1.yaml` from the lab instructions and open it in a plain-text editor.
2. Review its `Parameters`, `Resources`, and `Outputs`. Do not change it for this first deployment.
3. In the AWS console, open **CloudFormation**.
4. Choose **Create stack** → **With new resources (standard)**, then **Upload a template file**. (Some console versions may use slightly different button wording.)
5. Select `task1.yaml` and choose **Next**.
6. Set **Stack name** to `Lab`. Keep the provided CIDR parameter defaults, then choose **Next**.
7. Leave stack options at their defaults and choose **Next**.
8. Review the settings. Acknowledge use of custom-named resources if prompted, then choose **Create stack**.
9. Open the stack’s **Events** and **Resources** views. Refresh until the status is **`CREATE_COMPLETE`**.
10. Optional: Open the VPC console to inspect the VPC, then return to CloudFormation.

### AWS CLI alternative

These commands assume AWS CLI v2 is configured with lab credentials and the correct lab Region. Run them only if using the CLI instead of the console. Use the supplied template file.

```bash
aws cloudformation create-stack \
  --stack-name Lab \
  --template-body file://task1.yaml
```

Wait for creation to finish:

```bash
aws cloudformation wait stack-create-complete \
  --stack-name Lab
```

Check the status and resource inventory:

```bash
aws cloudformation describe-stacks \
  --stack-name Lab \
  --query 'Stacks[0].StackStatus'

aws cloudformation describe-stack-resources \
  --stack-name Lab
```

If creation fails, inspect the stack events:

```bash
aws cloudformation describe-stack-events \
  --stack-name Lab
```

### Verify and troubleshoot

- **Success:** Stack status is **`CREATE_COMPLETE`**; its Resources view lists the resources from the template.
- **Failure:** Inspect **Events** for the resource and reason. CLI equivalent: `describe-stack-events`.
- **Common causes:** Invalid YAML, wrong Region/account, resource naming conflicts, insufficient permissions, service quotas, or lab restrictions.
- **YAML caution:** Use spaces rather than tabs and preserve the template’s indentation.

---

## Task 2: Add an S3 bucket

### Objective

Add a bucket resource to the template, update the existing stack, and confirm that the update adds the bucket without unexpectedly changing the existing resources.

### Template edit

Under the top-level `Resources:` section, add a new, unique logical ID and the S3 bucket resource type. For example:

```yaml
Resources:
  # Add a unique logical ID here, then identify the S3 bucket resource type.
```

This is the two-line resource definition described in the lab. The logical ID must not duplicate another ID in the template. Do not place it under `Parameters`, `Outputs`, or inside another resource.

With no `BucketName` property specified, CloudFormation assigns a generated bucket name. The stack’s resource details show the resulting physical name.

### Console steps

1. Edit `task1.yaml` in a plain-text editor and save it.
2. In CloudFormation, select stack **Lab** and choose **Update**.
3. Choose **Replace current template** → **Upload a template file**, select the edited file, then choose **Next**.
4. Continue through stack details and options, leaving them unchanged unless the lab requires otherwise.
5. Review the proposed changes. Confirm the bucket is being **added** and that existing resources are not unexpectedly replaced or removed.
6. Choose **Update stack**.
7. Wait for **`UPDATE_COMPLETE`**, then check the **Resources** view for the bucket.
8. Optional: Inspect the bucket in the S3 console.

### AWS CLI alternative

Submit the updated template to the existing stack:

```bash
aws cloudformation update-stack \
  --stack-name Lab \
  --template-body file://task1.yaml
```

Wait for completion:

```bash
aws cloudformation wait stack-update-complete \
  --stack-name Lab
```

Inspect the stack resources:

```bash
aws cloudformation describe-stack-resources \
  --stack-name Lab
```

The console provides a review step before the update. For a CLI workflow that previews changes first, use a **change set** and inspect it before execution; `update-stack` directly submits the update.

### Verify and troubleshoot

- **Success:** Status is **`UPDATE_COMPLETE`** and Resources includes type `AWS::S3::Bucket`.
- **Wrong section or indentation:** Confirm the bucket is nested under `Resources:` and its indentation matches other resource IDs.
- **Duplicate logical ID:** Choose an unused identifier.
- **Unexpected update preview:** Pause and inspect the template before applying it.

---

## Task 3: Add an EC2 instance

### Objective

Add an SSM-backed AMI parameter and an EC2 instance that refers to the template’s existing subnet and security group.

### Add the AMI parameter

Place this under the existing top-level `Parameters:` section, aligned with the other parameter names:

```yaml
  AmazonLinuxAMIID:
    Type: AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>
    Default: /aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2
```

This parameter type resolves the Systems Manager Parameter Store value as an AMI ID for the stack’s Region. The path must be copied exactly.

### Add the EC2 resource

Under the top-level `Resources:` section, add an EC2 instance resource with a unique logical ID. Use the five properties specified in the lab: an AMI reference, the requested instance type, a security-group reference, a subnet reference, and the supplied Name tag.

**Hints:** `ImageId` should refer to the AMI parameter. `SecurityGroupIds` is a list, so its reference must be a list item. The security group and subnet references must match the logical IDs already present in your template exactly, including capitalization. Put `Tags` at the same level as the other instance properties.

### Console steps

1. Add the AMI parameter under `Parameters:` and the instance under `Resources:`. Save the template.
2. In CloudFormation, select **Lab** → **Update**.
3. Choose **Replace current template** and upload the updated YAML file.
4. Continue through the stack details and options pages.
5. Review the change preview. Confirm the EC2 instance is being added and existing resources are not unexpectedly replaced or removed.
6. Choose **Update stack**.
7. Wait for **`UPDATE_COMPLETE`**. Confirm the EC2 resource appears in the stack’s Resources view.
8. Optional: Inspect the instance in the EC2 console. Its Name tag should be **App Server**.

### AWS CLI alternative

```bash
aws cloudformation update-stack \
  --stack-name Lab \
  --template-body file://task1.yaml

aws cloudformation wait stack-update-complete \
  --stack-name Lab
```

Inspect resources or events:

```bash
aws cloudformation describe-stack-resources \
  --stack-name Lab

aws cloudformation describe-stack-events \
  --stack-name Lab
```

### Verify and troubleshoot

- **Success:** Stack status is **`UPDATE_COMPLETE`** and Resources includes type `AWS::EC2::Instance`.
- **AMI resolution issue:** Check the parameter type and the public SSM path exactly; the parameter must resolve in the selected Region.
- **Reference issue:** Check that `AppSecurityGroup` and `PublicSubnet` are actual logical IDs in this template.
- **YAML list issue:** Make sure `SecurityGroupIds` contains a `- !Ref ...` list item.
- **Unexpected replacement/removal:** Do not proceed until you understand the change preview.
- **Instance capacity or permission issue:** Check stack Events for the failure reason.

---

## Task 4: Delete the stack

### Objective

Delete the CloudFormation stack and its managed resources.

Deleting a stack normally deletes the resources CloudFormation manages in that stack. A bucket must be empty to delete; the lab-created bucket is expected to be empty. Retention policies or resource protection settings can affect cleanup, so check Events if deletion does not complete.

### Console steps

1. In CloudFormation, select stack **Lab**.
2. Choose **Delete**, then confirm **Delete stack**.
3. Wait for the stack to disappear from the list.
4. Optional: Check the S3, EC2, and VPC consoles to verify the lab resources are gone.

### AWS CLI alternative

```bash
aws cloudformation delete-stack \
  --stack-name Lab

aws cloudformation wait stack-delete-complete \
  --stack-name Lab
```

If deletion fails, inspect events while available:

```bash
aws cloudformation describe-stack-events \
  --stack-name Lab
```

### Verify and troubleshoot

- **Success:** The stack disappears from the console, or the CLI waiter completes successfully.
- **Non-empty bucket:** Empty it through the S3 console or an approved lab procedure, then retry deletion.
- **Wrong stack or Region:** Confirm the stack name and Region before deleting.
- **Retained/protected resource:** Inspect the resource configuration and stack Events.

---

## End the lab

Stack deletion and ending the lab are separate actions. After cleanup, return to the lab page:

1. Click **End Lab**.
2. Confirm with **Yes**.
3. Close the panel after it reports that cleanup has been initiated.

There is no AWS CLI command for the lab platform’s End Lab control.

## Quick review

| Lab stage | Expected result |
|---|---|
| Initial deployment | `CREATE_COMPLETE`; VPC and other defined network resources listed |
| Add S3 bucket | `UPDATE_COMPLETE`; S3 bucket listed |
| Add EC2 instance | `UPDATE_COMPLETE`; EC2 instance listed and tagged `App Server` |
| Delete stack | Stack removed; managed resources cleaned up |
| End lab | Lab platform confirms its cleanup action |

## Web visual references and documentation

Web search was unavailable: the search tool returned an error on its initial attempt and retry. The references below are included only because they were successfully fetched with the URL reader; their labels indicate that status. These are documentation pages and diagrams described in those pages—not images generated for this guide.

- **[fetched] [CloudFormation template sections](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-anatomy.html)** — Explains the purpose of template sections such as `Parameters`, `Resources`, and `Outputs`.
- **[fetched] [Update CloudFormation stacks using change sets](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks-changesets.html)** — Includes AWS’s change-set overview diagram and describes previewing additions, modifications, and deletions before execution.
- **[fetched] [Managing AWS resources as a single unit with CloudFormation stacks](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks.html)** — Describes stack creation, updates, and deletion, and the CloudFormation console and CLI options.
- **[fetched] [AWS::EC2::Instance resource reference](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-instance.html)** — Provides the EC2 resource syntax, YAML examples, and properties such as `ImageId`, `SecurityGroupIds`, and `SubnetId`.
- **[fetched] [AWS::S3::Bucket resource reference](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-bucket.html)** — Provides the S3 bucket resource syntax and examples; notes that buckets must be empty to delete.
- **[fetched] [AWS::EC2::VPC resource reference](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-ec2-vpc.html)** — Shows the VPC resource syntax and YAML example, including a CIDR block.

# Coaching Report

## Attempt feedback

You provided the lab instructions, but no work attempt or current stack status. That means I can’t diagnose a specific YAML error or tell which task you’ve completed. Work through the hints below one task at a time, and use the CloudFormation **Events** tab to inspect any failure before changing the template.

## Graduated hints

### Task 2: S3 bucket

1. **Nudge:** Find the top-level `Resources:` section. What other resource definitions are at that same indentation level?
2. **Stronger hint:** A resource needs a unique logical ID, and its `Type` must identify the AWS resource type. The lab says no `Properties` are needed.
3. **Debugging check:** Before uploading, verify the logical ID is nested under `Resources:` and the `Type` line is nested beneath that ID. Then check whether the update preview shows only the bucket being added.

### Task 3: EC2 instance

1. **Nudge:** Separate the work into two edits: first the AMI parameter under `Parameters:`, then the instance under `Resources:`.
2. **Stronger hint:** Map each requested property to its source: the AMI comes from the parameter; the security group and subnet come from existing logical IDs. Use `!Ref` for those references.
3. **Debugging check:** Compare indentation with nearby resources. Remember that `SecurityGroupIds` takes a list, and inspect the update preview for unintended replacement or deletion before applying it.

### Cleanup

Before deleting, confirm you selected the `Lab` stack in the lab’s assigned Region. Stack deletion and the lab platform’s **End Lab** action are separate steps.

## Concept check questions

1. **What is the difference between a template and a stack?**  
   *Why it matters:* The template describes the desired infrastructure; the stack is the managed deployment created from it.

2. **Why does the EC2 instance use `!Ref` for the subnet and security group?**  
   *Why it matters:* References connect resources and parameters so CloudFormation can resolve their values and dependencies.

3. **Why should you review a change preview before updating a stack?**  
   *Why it matters:* The preview can reveal unintended replacements, modifications, or deletions before you confirm them.

4. **What does the SSM-backed AMI parameter do?**  
   *Why it matters:* It lets the template obtain an AMI ID appropriate for the stack’s Region rather than hard-coding a regional image ID.

5. **Why are stack deletion and ending the lab different actions?**  
   *Why it matters:* Deleting the stack removes CloudFormation-managed resources; ending the lab closes the temporary lab session through its separate platform control.

## Self-test plan

1. **Read the template:** Identify its `Parameters`, `Resources`, and `Outputs`. Point out the logical IDs for the subnet and security group.
2. **Predict the change:** Before each update, state which resource you expect CloudFormation to add and which existing resources should remain unchanged.
3. **Check YAML structure:** Inspect indentation and list syntax, especially around resource IDs, `Properties`, and `SecurityGroupIds`.
4. **Verify each operation:** Confirm `CREATE_COMPLETE` or `UPDATE_COMPLETE`, then inspect the Resources tab.
5. **Practice troubleshooting:** If an operation fails, read the relevant CloudFormation Event and explain the reported reason before making a correction.
6. **Confirm cleanup:** Verify the stack is deleted, then separately end the lab.

## Next step

Start with Task 1 if you have not created the stack. If you have already completed it, focus on the next unfinished update, review its change preview carefully, and verify the final status and resources before moving on to cleanup.

## What's Next

Canvas data is unavailable because the provided lab instructions do not include a Canvas URL, so no outstanding assignments or labs could be retrieved. The current lab cannot be compared with an outstanding-work list, and a best next lab cannot be determined. Provide your school’s Canvas URL to retrieve the checklist; I won’t invent additional labs.