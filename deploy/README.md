# Putting Aisle online

You need an AWS account, the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) signed in to it, and [Terraform](https://developer.hashicorp.com/terraform/install). A server of this size costs roughly $20 a month.

1. **Create the server**

   ```bash
   cd infra
   echo 'alert_email = "you@example.com"' > terraform.tfvars
   terraform init
   terraform apply
   ```

   If it says the GitHub identity provider already exists, add `create_github_oidc_provider = false` to `terraform.tfvars`.

2. **Point the domain at it.** Add an A record for the site's address with the `server_ip` that Terraform shows.

3. **Save the API keys in AWS.** From the project folder, with your keys in `.env`:

   ```bash
   AWS_REGION=us-east-1 deploy/set-secrets.sh
   ```

4. **Connect GitHub.** Add the four `github_variables` that Terraform shows under Settings > Secrets and variables > Actions > Variables.

5. **Deploy.** Push to `main`, or run the last pipeline again. The first deploy also loads the product data, which takes a few minutes.

**Look inside the server:** use the `open_a_shell` command that Terraform shows.

**Remove everything and stop paying:** run `terraform destroy` in `infra`. This deletes saved conversations. The keys saved in step 3 stay until you delete them in Parameter Store.

Terraform keeps its records in `infra/terraform.tfstate` on your computer. Don't delete that file while the server exists.
