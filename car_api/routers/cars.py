from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from car_api.core.database import get_session
from car_api.core.security import get_current_user, verify_car_ownership
from car_api.models.cars import Brand, Car, FuelType, TransmissionType
from car_api.models.users import User
from car_api.schemas.cars import *

router = APIRouter()


@router.post(
    '/',
    response_model=CarPublicSchema,
    status_code=status.HTTP_201_CREATED,
    summary='Criar um novo carro',
)
async def create_car(
    car: CarSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    plate_exists = await db.scalar(
        select(exists().where(Car.plate == car.plate))
    )
    if plate_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Placa já cadastrada',
        )

    brand_exists = await db.scalar(
        select(exists().where(Brand.id == car.brand_id))
    )
    if not brand_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Marca não encontrada',
        )

    owner_exists = await db.scalar(
        select(exists().where(User.id == car.owner_id))
    )
    if not owner_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Proprietário não encontrado',
        )

    db_car = Car(
        model=car.model,
        factory_year=car.factory_year,
        model_year=car.model_year,
        color=car.color,
        plate=car.plate,
        fuel_type=car.fuel_type,
        transmission=car.transmission,
        price=car.price,
        description=car.description,
        is_available=car.is_available,
        brand_id=car.brand_id,
        owner_id=car.owner_id,
    )

    db.add(db_car)
    await db.commit()
    await db.refresh(db_car)

    result = await db.execute(
        select(Car)
        .options(selectinload(Car.brand), selectinload(Car.owner))
        .where(Car.id == db_car.id)
    )

    car_with_relations = result.scalar_one()

    return car_with_relations


@router.get(
    '/',
    response_model=CarPublicSchema,
    status_code=status.HTTP_200_OK,
    summary='Listar carros com filtros opcionais',
)
async def list_cars(
    current_user: User = Depends(get_current_user),
    offset: int = Query(
        0, ge=0, description='Número de itens a pular para paginação'
    ),
    limit: int = Query(
        100, ge=1, le=100, description='Número máximo de itens a retornar'
    ),
    search: Optional[str] = Query(
        None, description='Termo de busca para modelo ou cor'
    ),
    brand_id: Optional[int] = Query(
        None, description='ID da marca para filtrar'
    ),
    owner_id: Optional[int] = Query(
        None, description='ID do proprietário para filtrar'
    ),
    fuel_type: Optional[FuelType] = Query(
        None, description='Tipo de combustível para filtrar'
    ),
    transmission: Optional[TransmissionType] = Query(
        None, description='Tipo de transmissão para filtrar'
    ),
    is_available: Optional[bool] = Query(
        None, description='Disponibilidade para filtrar'
    ),
    min_price: Optional[float] = Query(
        None, ge=0, description='Preço mínimo para filtrar'
    ),
    max_price: Optional[float] = Query(
        None, ge=0, description='Preço máximo para filtrar'
    ),
    db: AsyncSession = Depends(get_session),
):
    query = select(Car).options(
        selectinload(Car.brand), selectinload(Car.owner)
    )

    if search:
        search_term = f'%{search}%'
        query = query.where(
            (Car.model.ilike(search_term))
            | (Car.color.ilike(search_term))
            | (Car.plate.ilike(search_term))
        )

    if brand_id is not None:
        query = query.where(Car.brand_id == brand_id)

    if owner_id is not None:
        query = query.where(Car.owner_id == owner_id)

    if fuel_type is not None:
        query = query.where(Car.fuel_type == fuel_type)

    if transmission is not None:
        query = query.where(Car.transmission == transmission)

    if is_available is not None:
        query = query.where(Car.is_available == is_available)

    if min_price is not None:
        query = query.where(Car.price >= min_price)

    if max_price is not None:
        query = query.where(Car.price <= max_price)

    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    cars = result.scalars().all()

    return {
        'cars': cars,
        'offset': offset,
        'limit': limit,
    }


@router.get(
    '/{car_id}',
    response_model=CarPublicSchema,
    status_code=status.HTTP_200_OK,
    summary='Obter detalhes de um carro por ID',
)
async def get_car(
    car_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Car)
        .options(selectinload(Car.brand), selectinload(Car.owner))
        .where(Car.id == car_id)
    )

    car = result.scalar_one_or_none()

    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Carro não encontrado',
        )

    verify_car_ownership(current_user, car.owner_id)

    return car


@router.put(
    '/{car_id}',
    response_model=CarPublicSchema,
    status_code=status.HTTP_200_OK,
    summary='Atualizar um carro por ID',
)
async def update_car(
    car_id: int,
    car_update: CarUpdateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    car = await db.get(Car, car_id)

    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Carro não encontrado',
        )

    verify_car_ownership(current_user, car.owner_id)
    update_data = car_update.model_dump(exclude_unset=True)

    if 'plate' in update_data and update_data['plate'] != car.plate:
        plate_exists = await db.scalar(
            select(
                exists().where(Car.plate == update_data['plate'])
                & (Car.id != car_id)
            )
        )
        if plate_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Placa já cadastrada',
            )

    if 'brand_id' in update_data:
        brand_exists = await db.scalar(
            select(exists().where(Brand.id == update_data['brand_id']))
        )
        if not brand_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Marca não encontrada',
            )

    if 'owner_id' in update_data:
        owner_exists = await db.scalar(
            select(exists().where(User.id == update_data['owner_id']))
        )
        if not owner_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Proprietário não encontrado',
            )

    for field, value in update_data.items():
        setattr(car, field, value)

    await db.commit()
    await db.refresh(car)

    result = await db.execute(
        select(Car)
        .options(selectinload(Car.brand), selectinload(Car.owner))
        .where(Car.id == car.id)
    )

    car_with_relations = result.scalar_one()

    return car_with_relations


@router.delete(
    '/{car_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Excluir um carro por ID',
)
async def delete_car(
    car_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    car = await db.get(Car, car_id)

    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Carro não encontrado',
        )

    verify_car_ownership(current_user, car.owner_id)

    await db.delete(car)
    await db.commit()
