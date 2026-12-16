"""
Serializers for the repeaters API.
"""

from rest_framework import serializers

from drf_writable_nested.serializers import WritableNestedModelSerializer
from drf_writable_nested.mixins import UniqueFieldsMixin

from associations.api.serializers import AssociationSerializer

from repeaters.models import (
    DimRf,
    DimFm,
    DimDstar,
    DimFusion,
    DimDmrTg,
    DimDmr,
    DimTetra,
    DimLocation,
    FactRepeater,
)


class DimRfSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = DimRf.__doc__

    class Meta:
        model = DimRf
        fields = "__all__"
        read_only_fields = ("channel", "band", "mode", "shift_mhz")
        # Remove the UniqueTogetherValidator for (tx_mhz, rx_mhz) since we handle
        # duplicate detection in create() and to_internal_value()
        validators = []

    def update(self, instance: DimRf, validated_data):
        instance.tx_mhz = validated_data.get("tx_mhz", instance.tx_mhz)
        instance.rx_mhz = validated_data.get("rx_mhz", instance.rx_mhz)
        instance.channel = validated_data.get("channel", instance.channel)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        Even on create, recycles existing objects if they exist.
        """
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return DimRf.objects.get(id=validated_data["id"])

        tx_mhz = validated_data.get("tx_mhz")
        rx_mhz = validated_data.get("rx_mhz")
        instance, instance_created = DimRf.objects.get_or_create(
            tx_mhz=tx_mhz, rx_mhz=rx_mhz, defaults=validated_data
        )
        if instance_created:
            return instance
        return self.update(instance, validated_data)

    def to_internal_value(self, data):
        """
        If tx_mhz and rx_mhz match an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        tx_mhz = data.get("tx_mhz")
        rx_mhz = data.get("rx_mhz")
        
        if tx_mhz is not None and rx_mhz is not None:
            existing = DimRf.objects.filter(
                tx_mhz=tx_mhz, rx_mhz=rx_mhz
            ).first()
            if existing:
                return {"id": existing.id}
        
        return super().to_internal_value(data)


class DimFmSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = DimFm.__doc__

    class Meta:
        model = DimFm
        fields = "__all__"
        validators = []

    def update(self, instance: DimFm, validated_data):
        instance.modulation = validated_data.get("modulation", instance.modulation)
        instance.ctcss = validated_data.get("ctcss", instance.ctcss)
        instance.ctcss_sql = validated_data.get("ctcss_sql", instance.ctcss_sql)
        instance.transit_pilot = validated_data.get(
            "transit_pilot", instance.transit_pilot
        )
        instance.bandwidth = validated_data.get("bandwidth", instance.bandwidth)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        If this combination exists, don't create it.
        If it doesn't exist, create it.
        """
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return DimFm.objects.get(id=validated_data["id"])

        instance, _ = DimFm.objects.get_or_create(
            **validated_data,
            defaults=validated_data,
        )
        return instance

    def to_internal_value(self, data):
        """
        If all unique combination fields match an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        modulation = data.get("modulation")
        ctcss = data.get("ctcss")
        ctcss_sql = data.get("ctcss_sql")
        transit_pilot = data.get("transit_pilot")
        bandwidth = data.get("bandwidth")
        
        # Only check if we have at least some meaningful data
        has_value = any(v is not None and v != "" for v in [
            modulation, ctcss, ctcss_sql, transit_pilot, bandwidth
        ])
        if has_value:
            existing = DimFm.objects.filter(
                modulation=modulation,
                ctcss=ctcss,
                ctcss_sql=ctcss_sql,
                transit_pilot=transit_pilot,
                bandwidth=bandwidth,
            ).first()
            if existing:
                return {"id": existing.id}
        
        return super().to_internal_value(data)


class DimDstarSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = DimDstar.__doc__

    class Meta:
        model = DimDstar
        fields = "__all__"
        validators = []

    def update(self, instance: DimDstar, validated_data):
        instance.gateway = validated_data.get("gateway", instance.gateway)
        instance.reflector = validated_data.get("reflector", instance.reflector)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        If this combination exists, don't create it.
        If it doesn't exist, create it.
        """
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return DimDstar.objects.get(id=validated_data["id"])

        instance, _ = DimDstar.objects.get_or_create(
            **validated_data,
            defaults=validated_data,
        )
        return instance

    def to_internal_value(self, data):
        """
        If gateway and reflector match an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        gateway = data.get("gateway")
        reflector = data.get("reflector")
        
        # Only check if we have at least some meaningful data
        has_value = (gateway is not None and gateway != "") or (reflector is not None and reflector != "")
        if has_value:
            existing = DimDstar.objects.filter(
                gateway=gateway,
                reflector=reflector,
            ).first()
            if existing:
                return {"id": existing.id}
        
        return super().to_internal_value(data)


class DimFusionSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = DimFusion.__doc__

    class Meta:
        model = DimFusion
        fields = "__all__"
        validators = []

    def update(self, instance: DimFusion, validated_data):
        instance.wiresx = validated_data.get("wiresx", instance.wiresx)
        instance.room_id = validated_data.get("room_id", instance.room_id)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        If this combination exists, don't create it.
        If it doesn't exist, create it.
        """
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return DimFusion.objects.get(id=validated_data["id"])

        instance, _ = DimFusion.objects.get_or_create(
            **validated_data,
            defaults=validated_data,
        )
        return instance

    def to_internal_value(self, data):
        """
        If wiresx and room_id match an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        wiresx = data.get("wiresx")
        room_id = data.get("room_id")
        
        # Only check if we have at least some meaningful data
        has_value = (wiresx is not None and wiresx != "") or (room_id is not None and room_id != "")
        if has_value:
            existing = DimFusion.objects.filter(
                wiresx=wiresx,
                room_id=room_id,
            ).first()
            if existing:
                return {"id": existing.id}
        
        return super().to_internal_value(data)


class DimDmrTgSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = DimDmrTg.__doc__

    class Meta:
        model = DimDmrTg
        fields = "__all__"
        validators = []

    def update(self, instance: DimDmrTg, validated_data):
        instance.name = validated_data.get("name", instance.name)
        instance.call_mode = validated_data.get("call_mode", instance.call_mode)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        If the ID exists, update it.
        If it doesn't exist, create it.
        """
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return DimDmrTg.objects.get(id=validated_data["id"])

        instance_id = validated_data["id"]
        instance, instance_created = DimDmrTg.objects.get_or_create(
            id=instance_id,
            defaults=validated_data,
        )
        if instance_created:
            return instance
        return self.update(instance, validated_data)

    def to_internal_value(self, data):
        """
        If id is provided and matches an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        instance_id = data.get("id")
        if instance_id is not None:
            existing = DimDmrTg.objects.filter(id=instance_id).first()
            if existing:
                return {"id": existing.id}
        
        return super().to_internal_value(data)


class DimDmrSerializer(  # pylint: disable=too-many-ancestors
    UniqueFieldsMixin, WritableNestedModelSerializer
):
    __doc__ = DimDmr.__doc__

    tg = DimDmrTgSerializer(many=False, required=True)
    ts1_tgs = DimDmrTgSerializer(many=True, required=True)
    ts2_tgs = DimDmrTgSerializer(many=True, required=True)

    class Meta:
        model = DimDmr
        fields = "__all__"


class DimTetraSerializer(  # pylint: disable=too-many-ancestors
    UniqueFieldsMixin, WritableNestedModelSerializer
):
    __doc__ = DimTetra.__doc__

    class Meta:
        model = DimTetra
        fields = "__all__"
        validators = []

    def update(self, instance: DimTetra, validated_data):
        instance.mcc = validated_data.get("mcc", instance.mcc)
        instance.mnc = validated_data.get("mnc", instance.mnc)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        If this combination exists, don't create it.
        If it doesn't exist, create it.
        """
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return DimTetra.objects.get(id=validated_data["id"])

        instance, _ = DimTetra.objects.get_or_create(
            **validated_data,
            defaults=validated_data,
        )
        return instance

    def to_internal_value(self, data):
        """
        If mcc and mnc match an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        mcc = data.get("mcc")
        mnc = data.get("mnc")
        
        if mcc is not None and mnc is not None:
            existing = DimTetra.objects.filter(
                mcc=mcc,
                mnc=mnc,
            ).first()
            if existing:
                return {"id": existing.id}
        
        return super().to_internal_value(data)


class DimLocationSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = DimLocation.__doc__

    class Meta:
        model = DimLocation
        fields = "__all__"
        validators = []

    def update(self, instance: DimLocation, validated_data):
        instance.latitude = validated_data.get("latitude", instance.latitude)
        instance.longitude = validated_data.get("longitude", instance.longitude)
        instance.region = validated_data.get("region", instance.region)
        instance.place = validated_data.get("place", instance.place)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        If the latitude and longitude exist, update it.
        If it doesn't exist, create it.
        """
        latitude = validated_data.get("latitude", None)
        longitude = validated_data.get("longitude", None)
        
        # to_internal_value already resolved this to an existing object's id.
        if latitude is None and longitude is None and "id" in validated_data:
            return DimLocation.objects.get(id=validated_data["id"])
        
        if latitude is not None and longitude is not None:
            instance, instance_created = DimLocation.objects.get_or_create(
                latitude=latitude,
                longitude=longitude,
                defaults=validated_data,
            )
            if instance_created:
                return instance
            return self.update(instance, validated_data)
        # If latitude or longitude are not provided, create a new object to store the bad
        # data.
        return DimLocation.objects.create(**validated_data)

    def to_internal_value(self, data):
        """
        If latitude and longitude match an existing record, return the full validated
        data with id attached, so extra fields (region, place) can be updated.
        Otherwise, create a new record.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        latitude = data.get("latitude")
        longitude = data.get("longitude")
        
        if latitude is not None and longitude is not None:
            existing = DimLocation.objects.filter(
                latitude=latitude, longitude=longitude
            ).first()
            if existing:
                validated = super().to_internal_value(data)
                validated["id"] = existing.id
                return validated
        
        return super().to_internal_value(data)


class FactRepeaterSerializer(  # pylint: disable=too-many-ancestors
    WritableNestedModelSerializer
):
    __doc__ = FactRepeater.__doc__

    info_rf = DimRfSerializer(many=False, required=False)
    info_fm = DimFmSerializer(many=False, required=False)
    info_dstar = DimDstarSerializer(many=False, required=False)
    info_fusion = DimFusionSerializer(many=False, required=False)
    info_dmr = DimDmrSerializer(many=False, required=False)
    info_holder = AssociationSerializer(many=False, required=False)
    info_location = DimLocationSerializer(many=False, required=False)
    info_tetra = DimTetraSerializer(many=False, required=False)

    class Meta:
        model = FactRepeater
        fields = "__all__"
