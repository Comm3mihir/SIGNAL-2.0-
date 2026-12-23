"""Trust only the dedicated direct endpoint for the new analysis schema."""


def analysis_connection(url):
    return (
        url.get_backend_name() == "postgresql"
        and url.host == "db.qfuqpusymlgjicpsmjcz.supabase.co"
        and url.port in (None, 5432)
        and url.database == "postgres"
        and url.username in ("s2_runtime", "s2_migrator")
        and dict(url.query) == {"sslmode": "verify-full"}
    )
