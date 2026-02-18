from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from car_api.core.database import get_session
from car_api.core.security import get_current_user
from car_api.models.cars import Brand, Car
from car_api.models.users import User
from car_api.schemas.brands import *
from car_api.schemas.cars import *

router = APIRouter()


@router.post(
    '/',
    response_model=BrandPublicSchema,
    status_code=status.HTTP_201_CREATED,
    summary='Criar uma nova marca',
)
async def create_brand(
    brand: BrandSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    name_exists = await db.scalar(
        select(exists().where(Brand.name == brand.name))
    )
    if name_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Nome da marca já cadastrada',
        )

    db_brand = Brand(
        name=brand.name,
        description=brand.description,
        is_active=brand.is_active,
    )

    db.add(db_brand)
    await db.commit()
    await db.refresh(db_brand)

    return db_brand


@router.get(
    '/',
    response_model=BrandListPublicSchema,
    status_code=status.HTTP_200_OK,
    summary='Listar marcas com filtros opcionais',
)
async def list_brands(
    current_user: User = Depends(get_current_user),
    offset: int = Query(
        0, ge=0, description='Número de itens a pular para paginação'
    ),
    limit: int = Query(
        100, ge=1, le=100, description='Número máximo de itens a retornar'
    ),
    search: Optional[str] = Query(
        None, description='Termo de busca para nome da marca'
    ),
    is_active: Optional[bool] = Query(
        None, description='Filtrar por status de atividade da marca'
    ),
    db: AsyncSession = Depends(get_session),
):
    query = select(Brand)

    if search:
        search_filter = f'%{search}%'
        query = query.where(Brand.name.ilike(search_filter))

    if is_active is not None:
        query = query.where(Brand.is_active == is_active)

    query = query.offset(offset).limit(limit)

    result = await db.execute(query)
    brands = result.scalars().all()

    return {'brands': brands, 'offset': offset, 'limit': limit}


@router.get(
    '/{brand_id}',
    response_model=BrandPublicSchema,
    status_code=status.HTTP_200_OK,
    summary='Obter detalhes de uma marca por ID',
)
async def get_brand(
    brand_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    brand = await db.get(Brand, brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Marca não encontrada',
        )
    return brand


@router.put(
    '/{brand_id}',
    response_model=BrandPublicSchema,
    status_code=status.HTTP_200_OK,
    summary='Atualizar uma marca por ID',
)
async def update_brand(
    brand_id: int,
    brand_update: BrandUpdateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    brand = await db.get(Brand, brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Marca não encontrada',
        )

    update_data = brand_update.model_dump(exclude_unset=True)

    if 'name' in update_data and update_data['name'] != brand.name:
        name_exists = await db.scalar(
            select(
                exists().where(Brand.name == update_data['name'])
                & (Brand.id != brand_id)
            )
        )

        if name_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Nome da marca já cadastrada',
            )

    for field, value in update_data.items():
        setattr(brand, field, value)

    await db.commit()
    await db.refresh(brand)

    return brand


@router.delete(
    '/{brand_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Excluir uma marca por ID',
)
async def delete_brand(
    brand_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    brand = await db.get(Brand, brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Marca não encontrada',
        )

    cars_count = await db.scalar(
        select(func.count()).select_from(Car).where(Car.brand_id == brand_id)
    )

    if cars_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Não posso excluir a marca, existem carros associados a ela',
        )

    await db.delete(brand)
    await db.commit()
