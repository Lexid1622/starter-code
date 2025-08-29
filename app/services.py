from datetime import date
from typing import Annotated, List, Optional

from fastapi import Depends
from sqlalchemy import Sequence, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Classroom, School, UserAccount, Assignment
from app.dependencies import get_database
from app.exceptions import ServiceException
from app.schemas import (
    ClassroomPostModel,
    ClassroomUpdateModel,
    SchoolPostModel,
    SchoolUpdateModel,
    UserAccountPostModel,
    UserAccountUpdateModel,
    AssignmentPostModel,
    AssignmentUpdateModel,
)


class BaseService:
    def __init__(self, database: Session) -> None:
        self.database = database

class AssignmentService(BaseService):
    def get(self, id: int ) -> Optional[Assignment]:
        stmt = select(Assignment).where(Assignment.id==id)
        return self.database.scalar(stmt)

    def get_list(self, ids: Optional[List[int]] = None,
                 classroom_ids: Optional[List[int]]= None,
                 user_account_ids:Optional[List[int]]=None
                 ) -> Sequence[Assignment]:
        stmt = select(Assignment)
        if ids:
            stmt = stmt.where(Assignment.id.contains(ids))
            return self.database.scalars(stmt).all()
        if classroom_ids:
            stmt = stmt.where(Assignment.classroom_id.contains(classroom_ids))
            return self.database.scalars(stmt).all()
        if user_account_ids:
            stmt = stmt.where(Assignment.user_account_id.contains(user_account_ids))
            return self.database.scalars(stmt).all()
        return self.database.scalars(stmt).all()


    def create(self, data: AssignmentPostModel):
        assignment = Assignment(
            title=data.title,
            body=data.body,
            submission_date=data.submission_date,
            classroom_id=data.classroom_id,
            user_account_id=data.user_account_id,
        )
        try:
            self.database.add(assignment)
            self.database.commit()
        except IntegrityError:
            self.database.rollback()
            raise ServiceException(f"Could not Create {data.title}")
        self.database.refresh(assignment)
        return assignment

    def update(self, id: int, data: AssignmentUpdateModel) -> Optional[Assignment]:
        if assignment := self.database.scalar(select(Assignment).where(Assignment.id == id)):
            if data.title:
                assignment.title = data.title
            if data.body:
                assignment.body=data.body
            if data.submission_date:
                assignment.submission_date = data.submission_date

            try:
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Could not Update {assignment.title}")
            return assignment

        return None

    def delete(self, id: int) -> None:
        if assignment := self.database.scalar(select(Assignment).where(Assignment.id == id)):
            try:
                self.database.delete(assignment)
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Failed to delete {assignment.title}")

        return None




class SchoolService(BaseService):
    def get(self, id: int) -> Optional[School]:
        stmt = select(School).where(School.id == id)
        return self.database.scalar(stmt)

    def get_list(self, ids: Optional[List[int]] = None) -> Sequence[School]:
        stmt = select(School)
        if ids:
            stmt = stmt.where(School.id.in_(ids))

        return self.database.scalars(stmt).all()

    def create(self, data: SchoolPostModel) -> School:
        school = School(name=data.name)
        try:
            self.database.add(school)
            self.database.commit()
        except IntegrityError:
            self.database.rollback()
            raise ServiceException(f"Could not Create {data.name}")
        self.database.refresh(school)
        return school

    def update(self, id: int, data: SchoolUpdateModel) -> Optional[School]:
        if school := self.database.scalar(select(School).where(School.id == id)):
            if data.name:
                school.name = data.name
            if data.classrooms:
                classrooms = self.database.scalars(
                    select(Classroom).where(Classroom.id.in_(data.classrooms))
                ).all()
                school.classrooms = classrooms
            if data.user_accounts:
                user_accounts = self.database.scalars(
                    select(UserAccount).where(UserAccount.id.in_(data.user_accounts))
                ).all()
                school.user_accounts = user_accounts

            try:
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Could not Update {school.name}")
            return school

        return None

    def delete(self, id: int) -> None:
        if school := self.database.scalar(select(School).where(School.id == id)):
            try:
                self.database.delete(school)
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Failed to delete {school.name}")

        return None


class ClassroomService(BaseService):
    def get(self, id: int) -> Optional[Classroom]:
        stmt = select(Classroom).where(Classroom.id == id)
        return self.database.scalar(stmt)

    def get_list(self, ids: Optional[List[int]] = None) -> Sequence[Classroom]:
        stmt = select(Classroom)
        if ids:
            stmt = stmt.where(Classroom.id.in_(ids))

        return self.database.scalars(stmt).all()

    def create(self, data: ClassroomPostModel) -> Classroom:
        classroom = Classroom(name=data.name, school_id=data.school_id)
        try:
            self.database.add(classroom)
            self.database.commit()
        except IntegrityError:
            self.database.rollback()
            raise ServiceException(f"Could not Create {data.name}")

        self.database.refresh(classroom)
        return classroom

    def update(self, id: int, data: ClassroomUpdateModel) -> Optional[Classroom]:
        if classroom := self.database.scalar(
            select(Classroom).where(Classroom.id == id)
        ):
            if data.name:
                classroom.name = data.name
            if data.user_accounts:
                user_accounts = self.database.scalars(
                    select(UserAccount).where(UserAccount.id.in_(data.user_accounts))
                ).all()
                classroom.user_accounts = user_accounts

            try:
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Could not Update {classroom.name}")
            return classroom

        return None

    def delete(self, id: int) -> None:
        if classroom := self.database.scalar(
            select(Classroom).where(Classroom.id == id)
        ):
            try:
                self.database.delete(classroom)
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Failed to delete {classroom.name}")

        return None


class UserAccountService(BaseService):
    def get(self, id: int) -> Optional[UserAccount]:
        stmt = select(UserAccount).where(UserAccount.id == id)
        return self.database.scalar(stmt)

    def get_list(self, ids: Optional[List[int]] = None) -> Sequence[UserAccount]:
        stmt = select(UserAccount)
        if ids:
            stmt = stmt.where(UserAccount.id.in_(ids))

        return self.database.scalars(stmt).all()

    def create(self, data: UserAccountPostModel) -> UserAccount:
        classrooms = self.database.scalars(
            select(Classroom).where(Classroom.id.in_(data.classrooms))
        ).all()
        user_account = UserAccount(
            name=data.name,
            email=data.email,
            is_student=data.is_student,
            school_id=data.school_id,
            classrooms=classrooms,
        )
        try:
            self.database.add(user_account)

            self.database.commit()
        except IntegrityError:
            self.database.rollback()
            raise ServiceException(f"Could not create {data.name}")

        self.database.refresh(user_account)

        return user_account

    def update(self, id: int, data: UserAccountUpdateModel) -> Optional[UserAccount]:
        if user_account := self.database.scalar(
            select(UserAccount).where(UserAccount.id == id)
        ):
            if data.name:
                user_account.name = data.name
            if data.email:
                user_account.email = data.email
            if data.is_student:
                user_account.is_student = data.is_student

            try:
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Could not Update {user_account.name}")
            return user_account

        return None

    def delete(self, id: int) -> None:
        if user_account := self.database.scalar(
            select(UserAccount).where(UserAccount.id == id)
        ):
            try:
                self.database.delete(user_account)
                self.database.commit()
            except IntegrityError:
                self.database.rollback()
                raise ServiceException(f"Failed to delete {user_account.name}")

        return None


class ServiceDependency:
    def __init__(self, class_name: str):
        self.service_class = globals().get(class_name)

    def __call__(self, db: Annotated[Session, Depends(get_database)]):
        return self.service_class(db)

