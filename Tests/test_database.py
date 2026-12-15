import pytest
from database import database as db


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    # Use a separate temporary database for each test
    database_path = tmp_path / "test_planner.db"

    monkeypatch.setattr(db, "DATABASE_NAME", str(database_path))

    db.create_database()

    return database_path


# 1. Tests whether a task can be saved and retrieved
def test_save_and_load_task(test_db):
    task_id = db.save_task(
        "Physics homework",
        "Physics",
        "Homework",
        "2026-12-15",
        2.5,
        4.5
    )

    tasks = db.load_tasks()

    assert len(tasks) == 1
    assert tasks[0]["task_id"] == task_id
    assert tasks[0]["title"] == "Physics homework"
    assert tasks[0]["subject"] == "Physics"
    assert tasks[0]["estimated_hours"] == 2.5


# 2. Tests whether a specific task can be retrieved by ID
def test_get_task_by_id(test_db):
    task_id = db.save_task(
        "Chemistry revision",
        "Chemistry",
        "Revision",
        "2026-12-16",
        3,
        5.0
    )

    task = db.get_task(task_id)

    assert task["task_id"] == task_id
    assert task["title"] == "Chemistry revision"


# 3. Tests whether an existing task can be updated
def test_update_task(test_db):
    task_id = db.save_task(
        "Maths homework",
        "Mathematics AA",
        "Homework",
        "2026-12-15",
        2,
        3.0
    )

    db.update_task(
        task_id,
        "Maths HL revision",
        "Mathematics AA",
        "Revision",
        "2026-12-17",
        4,
        6.0
    )

    task = db.get_task(task_id)

    assert task["title"] == "Maths HL revision"
    assert task["task_type"] == "Revision"
    assert task["estimated_hours"] == 4
    assert task["priority"] == 6.0


# 4. Tests whether a task can be deleted
def test_delete_task(test_db):
    task_id = db.save_task(
        "English essay",
        "English A Language & Literature",
        "Homework",
        "2026-12-18",
        2,
        3.0
    )

    db.delete_task(task_id)

    tasks = db.load_tasks()

    assert len(tasks) == 0


# 5. Tests whether task data persists between connections
def test_task_persistence(test_db):
    task_id = db.save_task(
        "Biology assignment",
        "Biology",
        "Assignment",
        "2026-12-20",
        5,
        7.5
    )

    # Open a new database connection through load_tasks()
    tasks = db.load_tasks()

    assert len(tasks) == 1
    assert tasks[0]["task_id"] == task_id
    assert tasks[0]["title"] == "Biology assignment"
    # 6. Tests whether milestone tasks retain their parent task ID
def test_parent_task_relationship(test_db):
    parent_id = db.save_task(
        "Physics IA",
        "Physics",
        "IA",
        "2026-12-20",
        10,
        8.0
    )

    child_id = db.save_task(
        "Physics IA Research",
        "Physics",
        "IA Milestone",
        "2026-12-12",
        2,
        3.0,
        parent_task_id=parent_id
    )

    child = db.get_task(child_id)

    assert child["parent_task_id"] == parent_id
### 7. Tests whether completing a parent task also completes its milestones

def test_completing_parent_completes_milestones(test_db):
    parent_id = db.save_task(
        "Physics IA",
        "Physics",
        "IA",
        "2026-12-20",
        10,
        8.0
    )

    child_id = db.save_task(
        "Physics IA Research",
        "Physics",
        "IA Milestone",
        "2026-12-12",
        2,
        3.0,
        parent_task_id=parent_id
    )

    db.mark_task_complete(parent_id)

    parent = db.get_task(parent_id)
    child = db.get_task(child_id)

    assert parent["completed"] == 1
    assert child["completed"] == 1


### 8. Tests whether completing one milestone leaves the parent incomplete
def test_parent_remains_incomplete_if_milestones_remain(test_db):
    parent_id = db.save_task(
        "Chemistry IA",
        "Chemistry",
        "IA",
        "2026-12-20",
        10,
        8.0
    )

    child1_id = db.save_task(
        "Chemistry Research",
        "Chemistry",
        "IA Milestone",
        "2026-12-12",
        2,
        3.0,
        parent_task_id=parent_id
    )

    child2_id = db.save_task(
        "Chemistry Data Analysis",
        "Chemistry",
        "IA Milestone",
        "2026-12-15",
        2,
        3.0,
        parent_task_id=parent_id
    )

    db.mark_task_complete(child1_id)

    parent = db.get_task(parent_id)
    child1 = db.get_task(child1_id)
    child2 = db.get_task(child2_id)

    assert parent["completed"] == 0
    assert child1["completed"] == 1
    assert child2["completed"] == 0


### 9. Tests whether completing the final milestone automatically completes the parent

def test_completing_final_milestone_completes_parent(test_db):
    parent_id = db.save_task(
        "Chemistry IA",
        "Chemistry",
        "IA",
        "2026-12-20",
        10,
        8.0
    )

    child1_id = db.save_task(
        "Chemistry Research",
        "Chemistry",
        "IA Milestone",
        "2026-12-12",
        2,
        3.0,
        parent_task_id=parent_id
    )

    child2_id = db.save_task(
        "Chemistry Data Analysis",
        "Chemistry",
        "IA Milestone",
        "2026-12-15",
        2,
        3.0,
        parent_task_id=parent_id
    )

    db.mark_task_complete(child1_id)
    db.mark_task_complete(child2_id)

    parent = db.get_task(parent_id)
    child1 = db.get_task(child1_id)
    child2 = db.get_task(child2_id)

    assert child1["completed"] == 1
    assert child2["completed"] == 1
    assert parent["completed"] == 1