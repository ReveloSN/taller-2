from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class DeploymentRecord:
    version: str
    branch: str
    deployed_by_job_id: str
    deployed_at: datetime = field(default_factory=datetime.now)
    status: str = "Activa"
