Security policy

If you discover a security vulnerability in this project, please follow these steps:

1. Revoke or rotate any exposed credentials immediately on the provider side (Supabase, GitHub, AWS, ...).
2. Remove the sensitive data from the repository and its history (use `git filter-repo` or BFG repo cleaner).
3. Create a minimal, private report describing the issue and the steps to reproduce. Send it to the repository owner via a private channel (email or GitHub private message).

Guidance for rotation

- Supabase: rotate anon & service_role keys from the Supabase project settings.
- GitHub: delete any exposed PATs and create new ones in Settings > Developer settings > Personal access tokens.
- AWS: rotate IAM access keys and rotate secrets in Secrets Manager.

Temporary mitigation

- Remove the file from the repo and replace sensitive values with placeholders in `.env.example`.
- Mark the issue as resolved once the keys are rotated and history cleaned.

