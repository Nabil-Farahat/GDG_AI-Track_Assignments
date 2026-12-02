from typing import Optional

# Classes

# Create Class: DeliveryAddress
class DeliveryAddress:
    def __init__(self, city, street, building_number):
        self.City = city
        self.Street = street
        self.BuildingNumber = building_number

    def GetFullAddress(self):
        return f"{self.BuildingNumber} {self.Street}, {self.City}"


# Create Class: Shipment
class Shipment:
    def __init__(self, tracking_code, description, weight, delivery_fee, destination):
        self.__tracking_code = tracking_code
        self.__description = ""
        self.__weight = 0
        self.__delivery_fee = 0
        self.Description = description
        self.Weight = weight
        self.__set_delivery_fee(delivery_fee)
        self.Destination = destination

    @property
    def TrackingCode(self):
        return self.__tracking_code

    @property
    def Description(self):
        return self.__description

    @Description.setter
    def Description(self, value):
        if value is None or str(value).strip() == "":
            raise ValueError("Description cannot be empty.")
        self.__description = str(value).strip()

    @property
    def Weight(self):
        return self.__weight

    @Weight.setter
    def Weight(self, value):
        if value <= 0:
            raise ValueError("Weight must be greater than 0.")
        self.__weight = value

    @property
    def DeliveryFee(self):
        return self.__delivery_fee

    def __set_delivery_fee(self, value):
        if value < 0:
            raise ValueError("Delivery fee cannot be negative.")
        self.__delivery_fee = value

    @property
    def EstimatedCost(self):
        return self.DeliveryFee + (self.Weight * 5)

    def UpdateDeliveryFee(self, new_fee):
        if new_fee > 0:
            self.__set_delivery_fee(new_fee)

    def PrintShipment(self):
        print("---Tracking Code:")
        print(f"{self.TrackingCode} Description:")
        print(f"{self.Description} Weight: {self.Weight} KG")
        print(f"Delivery Fee: {self.DeliveryFee} EGP")
        print(f"Destination: {self.Destination.GetFullAddress()}")
        print(f"Estimated Cost: {self.EstimatedCost} EGP")
        print()


# Create Class: DeliveryCenter
class DeliveryCenter:
    CAPACITY = 10

    def __init__(self):
        self.__shipments: list[Optional[Shipment]] = [None] * DeliveryCenter.CAPACITY

    def __getitem__(self, index: int) -> Optional[Shipment]:
        if 0 <= index < DeliveryCenter.CAPACITY:
            return self.__shipments[index]
        return None

    def __setitem__(self, index: int, shipment: Optional[Shipment]) -> None:
        if 0 <= index < DeliveryCenter.CAPACITY:
            self.__shipments[index] = shipment

    def AddShipment(self, shipment: Shipment) -> bool:
        for i in range(DeliveryCenter.CAPACITY):
            if self.__shipments[i] is None:
                self.__shipments[i] = shipment
                return True
        return False

    @staticmethod
    def Capacity():
        return DeliveryCenter.CAPACITY


# main
def main():

    center = DeliveryCenter()
    for i in range(1, 4):
        print(f"Enter Shipment {i} Data")
        try:
            code = input("Tracking Code: ")
            description = input("Description: ")
            weight = float(input("Weight: "))
            fee = float(input("Delivery Fee: "))
            city = input("City: ")
            street = input("Street: ")
            building = int(input("Building Number: "))

            weight = int(weight) if weight == int(weight) else weight
            fee = int(fee) if fee == int(fee) else fee

            address = DeliveryAddress(city, street, building)
            shipment = Shipment(code, description, weight, fee, address)

            if center.AddShipment(shipment):
                print("\nShipment added successfully.\n")
            else:
                print("\nDelivery center is full.\n")
        except ValueError as e:
            print(f"\nInvalid data: {e}\n")

    print("--- All Shipments")
    for i in range(DeliveryCenter.CAPACITY):
        shipment: Optional[Shipment] = center[i]
        if shipment is not None:
            shipment.PrintShipment()

    search_code = input("Enter a tracking code to search: ")

    found: Optional[Shipment] = None
    for i in range(DeliveryCenter.CAPACITY):
        shipment: Optional[Shipment] = center[i]
        if shipment is not None and shipment.TrackingCode == search_code:
            found = shipment
            break
    if found is not None:
        print(f"Shipment found: {found.TrackingCode} - {found.Description}\n")
        found.PrintShipment()
    else:
        print("Shipment not found.")

main()