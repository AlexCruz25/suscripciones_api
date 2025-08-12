from fastapi import status
def test_create_customer(client):
    response=client.post(
        "/customer",
        json={
            "name":"Brian Aira",
            "email": "brianaira@gmail.com",
            "phone":1
        },
        
    )
    assert response.status_code==status.HTTP_201_CREATED
    # data =response.json()
    # assert data["name"]=="Brian Aira"
    # assert data["email"]=="brianaira@gmail.com"
    # assert data["phone"]==1
    # assert "id" in data
    
def test_read_customer(client):
    response=client.post(
        "/customer",
        json={
            "name":"Brian Aira",
            "email": "brianaira@gmail.com",
            "phone":1
        },
        
    )
    assert response.status_code==status.HTTP_201_CREATED
    customer_id: int=response.json()["id"]
    response_read=client.get(
        f"/customer/{customer_id}"
    )
    assert response_read.status_code==status.HTTP_200_OK
    assert response_read.json()["name"]=="Brian Aira"