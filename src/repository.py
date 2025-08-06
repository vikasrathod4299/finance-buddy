from typing import TypeVar, Generic, Type, Optional, List, Dict, Any, Union
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status
import uuid

from src.models import BaseModel

# Generic type for models
ModelType = TypeVar("ModelType", bound=BaseModel)

class BaseRepository(Generic[ModelType]):
    """Base repository class with common database operations"""
    
    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db
    
    # ========================================================================
    # CREATE OPERATIONS
    # ========================================================================
    
    def create(self, obj_data: Dict[str, Any]) -> ModelType:
        """Create new record"""
        try:
            db_obj = self.model(**obj_data)
            self.db.add(db_obj)
            self.db.commit()
            self.db.refresh(db_obj)
            return db_obj
            
        except IntegrityError as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Data integrity error: {str(e)}"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )
    
    def create_many(self, obj_list: List[Dict[str, Any]]) -> List[ModelType]:
        """Create multiple records"""
        try:
            db_objs = [self.model(**obj_data) for obj_data in obj_list]
            self.db.add_all(db_objs)
            self.db.commit()
            for obj in db_objs:
                self.db.refresh(obj)
            return db_objs
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )
    
    # ========================================================================
    # READ OPERATIONS
    # ========================================================================
    
    def find_by_id(self, id: Union[str, uuid.UUID]) -> Optional[ModelType]:
        """Find record by ID"""
        try:
            if isinstance(id, str):
                id = uuid.UUID(id)
            return self.db.query(self.model).filter(self.model.id == id).first()
        except ValueError:
            return None
    
    def find_one(self, **filters) -> Optional[ModelType]:
        """Find one record by filters"""
        query = self.db.query(self.model)
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.first()
    
    def find_many(self, **filters) -> List[ModelType]:
        """Find multiple records by filters"""
        query = self.db.query(self.model)
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.all()
    
    def find_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """Find all records with pagination"""
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def count(self, **filters) -> int:
        """Count records"""
        query = self.db.query(self.model)
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.count()
    
    def exists(self, **filters) -> bool:
        """Check if record exists"""
        return self.count(**filters) > 0
    
    # ========================================================================
    # UPDATE OPERATIONS
    # ========================================================================
    
    def update_by_id(self, id: Union[str, uuid.UUID], update_data: Dict[str, Any]) -> Optional[ModelType]:
        """Update record by ID"""
        try:
            db_obj = self.find_by_id(id)
            if not db_obj:
                return None
            
            for key, value in update_data.items():
                if hasattr(db_obj, key):
                    setattr(db_obj, key, value)
            
            self.db.commit()
            self.db.refresh(db_obj)
            return db_obj
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Update error: {str(e)}"
            )
    
    def update_one(self, filters: Dict[str, Any], update_data: Dict[str, Any]) -> Optional[ModelType]:
        """Update one record by filters"""
        db_obj = self.find_one(**filters)
        if not db_obj:
            return None
        return self.update_by_id(db_obj.id, update_data)
    
    def update_many(self, filters: Dict[str, Any], update_data: Dict[str, Any]) -> int:
        """Update multiple records"""
        try:
            query = self.db.query(self.model)
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)
            
            count = query.update(update_data, synchronize_session=False)
            self.db.commit()
            return count
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Update error: {str(e)}"
            )
    
    # ========================================================================
    # DELETE OPERATIONS
    # ========================================================================
    
    def delete_by_id(self, id: Union[str, uuid.UUID]) -> bool:
        """Delete record by ID"""
        try:
            db_obj = self.find_by_id(id)
            if not db_obj:
                return False
            
            self.db.delete(db_obj)
            self.db.commit()
            return True
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Delete error: {str(e)}"
            )
    
    def delete_one(self, **filters) -> bool:
        """Delete one record by filters"""
        db_obj = self.find_one(**filters)
        if not db_obj:
            return False
        return self.delete_by_id(db_obj.id)
    
    def delete_many(self, **filters) -> int:
        """Delete multiple records"""
        try:
            query = self.db.query(self.model)
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)
            
            count = query.count()
            query.delete(synchronize_session=False)
            self.db.commit()
            return count
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Delete error: {str(e)}"
            )
    
    # ========================================================================
    # ADVANCED OPERATIONS
    # ========================================================================
    
    def find_one_and_update(self, filters: Dict[str, Any], update_data: Dict[str, Any]) -> Optional[ModelType]:
        """Find and update in one operation"""
        return self.update_one(filters, update_data)
    
    def find_one_and_delete(self, **filters) -> Optional[ModelType]:
        """Find and delete in one operation"""
        db_obj = self.find_one(**filters)
        if db_obj:
            self.delete_by_id(db_obj.id)
        return db_obj
    
    def upsert(self, filters: Dict[str, Any], update_data: Dict[str, Any]) -> ModelType:
        """Update if exists, create if not"""
        db_obj = self.find_one(**filters)
        if db_obj:
            return self.update_by_id(db_obj.id, update_data)
        else:
            return self.create({**filters, **update_data})
