from unittest.mock import AsyncMock, Mock

import pytest

from app.crud.org import CRUDOrg
from app.models.org import Org
from app.schemas.org import OrgCreate


pytestmark = pytest.mark.asyncio


async def test_create_org_commits_and_returns_eager_loaded_org():
    db = AsyncMock()
    db.add = Mock()
    crud = CRUDOrg(Org)
    loaded_org = Org(id=1, public_id="00000000-0000-0000-0000-000000000101", name="Acme", description="Org description", created_by=1)
    crud.get_org_with_projects = AsyncMock(return_value=loaded_org)

    async def assign_id():
        created_org = db.add.call_args.args[0]
        created_org.id = 1

    db.flush.side_effect = assign_id

    result = await crud.create_org(
        db,
        obj_in=OrgCreate(name="Acme", description="Org description"),
        creator_id=1,
    )

    db.add.assert_called_once()
    db.flush.assert_awaited_once()
    db.commit.assert_awaited_once()
    crud.get_org_with_projects.assert_awaited_once_with(db, org_id=1)
    assert result is loaded_org
