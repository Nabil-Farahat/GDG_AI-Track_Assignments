from decimal import Decimal, InvalidOperation
from typing import Optional

def _text(v, name):
    if v is None or str(v).strip() == "":
        raise ValueError(f"{name} cannot be empty.")
    return str(v).strip()

def _dec(v, name, allow_zero=False):
    try:
        d = Decimal(str(v).strip())
    except InvalidOperation:
        raise ValueError(f"{name} must be a valid number.")
    if not d.is_finite() or d < 0 or (d == 0 and not allow_zero):
        raise ValueError(f"{name} must be greater than {'or equal to ' if allow_zero else ''}0.")
    return d

def _int(v, name):
    try:
        if isinstance(v, (bool, float)):
            raise ValueError
        n = int(str(v).strip())
    except ValueError:
        raise ValueError(f"{name} must be an integer.")
    if n <= 0:
        raise ValueError(f"{name} must be greater than 0.")
    return n

class DeliveryAddress:
    def __init__(self, city, street, building_number):
        self.City = _text(city, "City")
        self.Street = _text(street, "Street")
        self.BuildingNumber = _int(building_number, "Building number")

    def GetFullAddress(self):
        return f"{self.BuildingNumber} {self.Street}, {self.City}"

class Shipment:
    def __init__(self, tracking_code, description, weight, delivery_fee, destination):
        self.__tracking_code = _text(tracking_code, "Tracking code")
        self.Description, self.Weight = description, weight
        self.DeliveryFee, self.Destination = delivery_fee, destination

    @property
    def TrackingCode(self):  # read-only
        return self.__tracking_code

    @property
    def Description(self):
        return self.__description

    @Description.setter
    def Description(self, v):
        self.__description = _text(v, "Description")

    @property
    def Weight(self):
        return self.__weight

    @Weight.setter
    def Weight(self, v):
        self.__weight = _dec(v, "Weight")

    @property
    def DeliveryFee(self):
        return self.__fee

    @DeliveryFee.setter
    def DeliveryFee(self, v):
        self.__fee = _dec(v, "Delivery fee")

    @property
    def Destination(self):
        return self.__destination

    @Destination.setter
    def Destination(self, v):
        if not isinstance(v, DeliveryAddress):
            raise ValueError("Destination must be a DeliveryAddress object.")
        self.__destination = v

    @property
    def EstimatedCost(self):
        return self.DeliveryFee + self.Weight * 5

    def UpdateDeliveryFee(self, new_fee):
        self.DeliveryFee = new_fee

    def PrintShipment(self):
        print(f"Tracking Code       : {self.TrackingCode}")
        print(f"Description         : {self.Description}")
        print(f"Weight              : {self.Weight} KG")
        print(f"Delivery Fee        : {self.DeliveryFee} EGP")
        print(f"Destination         : {self.Destination.GetFullAddress()}")
        self._PrintExtras()
        print(f"Estimated Cost      : {self.EstimatedCost} EGP")

    def _PrintExtras(self):  # subclasses add their own lines here
        pass

class StandardShipment(Shipment):
    def PrintShipment(self):
        print("Standard Shipment")
        super().PrintShipment()

class ExpressShipment(Shipment):
    def __init__(self, tracking_code, description, weight, delivery_fee, destination, extra_fee):
        super().__init__(tracking_code, description, weight, delivery_fee, destination)
        self.ExtraFee = extra_fee

    @property
    def ExtraFee(self):
        return self.__extra_fee

    @ExtraFee.setter
    def ExtraFee(self, v):
        self.__extra_fee = _dec(v, "Extra fee", allow_zero=True)

    @property
    def EstimatedCost(self):
        return self.DeliveryFee + self.Weight * 5 + self.ExtraFee

    def PrintShipment(self):
        print("Express Shipment")
        super().PrintShipment()

    def _PrintExtras(self):
        print(f"Extra Fee           : {self.ExtraFee} EGP")

class InternationalShipment(Shipment):
    def __init__(self, tracking_code, description, weight, delivery_fee, destination,
                 destination_country, customs_fee):
        super().__init__(tracking_code, description, weight, delivery_fee, destination)
        self.DestinationCountry, self.CustomsFee = destination_country, customs_fee

    @property
    def DestinationCountry(self):
        return self.__country

    @DestinationCountry.setter
    def DestinationCountry(self, v):
        self.__country = _text(v, "Destination country")

    @property
    def CustomsFee(self):
        return self.__customs

    @CustomsFee.setter
    def CustomsFee(self, v):
        self.__customs = _dec(v, "Customs fee", allow_zero=True)

    @property
    def EstimatedCost(self):
        return self.DeliveryFee + self.Weight * 5 + self.CustomsFee

    def PrintShipment(self):
        print("International Shipment")
        super().PrintShipment()

    def _PrintExtras(self):
        print(f"Destination Country : {self.DestinationCountry}")
        print(f"Customs Fee         : {self.CustomsFee} EGP")


class DeliveryCenter:
    CAPACITY = 20

    def __init__(self, center_name):
        self.__center_name = _text(center_name, "Center name")
        self.__shipments: list[Optional[Shipment]] = [None] * self.CAPACITY  # private array

    @property
    def CenterName(self):
        return self.__center_name

    @property
    def Shipments(self):  # read-only view of stored shipments
        return tuple(s for s in self.__shipments if s is not None)

    def __getitem__(self, i):
        return self.__shipments[i] if isinstance(i, int) and 0 <= i < self.CAPACITY else None

    def __setitem__(self, i, shipment):
        if not isinstance(i, int) or not 0 <= i < self.CAPACITY:
            return  # invalid index: do nothing
        if shipment is not None and not isinstance(shipment, Shipment):
            raise TypeError("Only Shipment objects can be stored.")
        self.__shipments[i] = shipment

    def AddShipment(self, shipment):
        if not isinstance(shipment, Shipment):
            raise TypeError("Invalid shipment object.")
        for i, s in enumerate(self.__shipments):
            if s is None:
                self.__shipments[i] = shipment
                return True
        return False

    def FindShipment(self, code):
        return next((s for s in self.Shipments if s.TrackingCode == code), None)
#عايز اعدل علي الفانكشن دي و اعمل حالات اكتر زي دخل NA مثلا علشان مش عايز تشيل حاجه و رساله مخصوصه ب rasie.ValueError من sys ولكن فاكس
    def RemoveShipment(self, tracking_code):
        for i, s in enumerate(self.__shipments):
            if s is not None and s.TrackingCode == tracking_code:
                del self.__shipments[i]          # remove and shift the rest left
                self.__shipments.append(None)
                return True
        return False

    def PrintAllShipments(self):
        print("\n" + "=" * 45 + f"\nDelivery Center : {self.CenterName}\n" + "=" * 45)
        if not self.Shipments:
            print("No shipments available.")
        for s in self.Shipments:
            print()
            s.PrintShipment()
            print("-" * 45)

def Ask(prompt, convert):
    """Keep asking until `convert` accepts the input."""
    while True:
        try:
            return convert(input(prompt))
        except ValueError as e:
            print(f"Invalid input: {e}")

def ReadBase(center):
    def code(v):
        v = _text(v, "Tracking code")
        if center.FindShipment(v):
            raise ValueError("Tracking code already exists.")
        return v

    c = Ask("Tracking Code: ", code)
    d = Ask("Description: ", lambda v: _text(v, "Description"))
    w = Ask("Weight (KG): ", lambda v: _dec(v, "Weight"))
    f = Ask("Delivery Fee (EGP): ", lambda v: _dec(v, "Delivery fee"))
    addr = DeliveryAddress(
        Ask("City: ", lambda v: _text(v, "City")),
        Ask("Street: ", lambda v: _text(v, "Street")),
        Ask("Building Number: ", lambda v: _int(v, "Building number")),
    )
    return c, d, w, f, addr

def main():
    print("=" * 50 + "\n     SMART DELIVERY MANAGEMENT SYSTEM\n" + "=" * 50)
    center = DeliveryCenter(Ask("\nEnter Delivery Center Name: ", lambda v: DeliveryCenter(v).CenterName))

    for title, cls, extras in [
        ("Standard", StandardShipment, []),
        ("Express", ExpressShipment, [("Extra Fee (EGP): ", lambda v: _dec(v, "Extra fee", True))]),
        ("International", InternationalShipment, [
            ("Destination Country: ", lambda v: _text(v, "Destination country")),
            ("Customs Fee (EGP): ", lambda v: _dec(v, "Customs fee", True))]),
    ]:
        print(f"\n--- {title} Shipment ---")
        base = ReadBase(center)
        shipment = cls(*base, *[Ask(p, c) for p, c in extras])
        print("Shipment Added Successfully." if center.AddShipment(shipment) else "Delivery center is full.")

    print("\nALL SHIPMENTS")
    center.PrintAllShipments()

    found = center.FindShipment(input("\nEnter Tracking Code to Search: ").strip())
    if found:
        print("\nShipment Found:")
        found.PrintShipment()
    else:
        print("\nShipment Not Found.")

    removed = center.RemoveShipment(input("\nEnter Tracking Code to Remove: ").strip())
    print("\nShipment Removed Successfully." if removed else "\nShipment Not Found. Nothing Was Removed.")

    print("\nREMAINING SHIPMENTS")
    center.PrintAllShipments()

if __name__ == "__main__":
    main()