# MariaDB root password. Generated here, kept in state and Secrets Manager
# only; ci/deploy.sh reads it from Secrets Manager for the Helm release.
resource "random_password" "mariadb" {
  length  = 24
  special = false
}

resource "aws_secretsmanager_secret" "mariadb" {
  name                    = local.names.secret_db
  description             = "Roll Call MariaDB root password."
  recovery_window_in_days = 0 # lab: allow destroy and re-create under the same name
  tags = {
    component = local.component.data_store
    yor_trace = "c5c408c9-c500-42b8-9b31-17990d9fa9e5"
  }
}

resource "aws_secretsmanager_secret_version" "mariadb" {
  secret_id     = aws_secretsmanager_secret.mariadb.id
  secret_string = random_password.mariadb.result
}
