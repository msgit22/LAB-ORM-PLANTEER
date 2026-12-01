from django.shortcuts import render, redirect, get_object_or_404
from .models import Plant, Comment, Country

# Create your views here.


def all_plants_view(request):
    plants = Plant.objects.all().order_by("-created_at")

    category = request.GET.get("category", "")
    is_edible = request.GET.get("is_edible", "")
    country = request.GET.get("country", "")

    if category:
        plants = plants.filter(category=category)

    if is_edible == "true":
        plants = plants.filter(is_edible=True)
    elif is_edible == "false":
        plants = plants.filter(is_edible=False)

    if country:
        plants = plants.filter(countries__id=country)

    context = {
        "plants": plants,
        "categories": Plant.CategoryChoices.choices,
        "countries": Country.objects.all().order_by("name"),
        "selected_category": category,
        "selected_edible": is_edible,
        "selected_country": country,
    }
    return render(request, "plants/all_plants.html", context)


def add_plant_view(request):
    if request.method == "POST":
        plant = Plant.objects.create(
            name=request.POST["name"],
            about=request.POST["about"],
            used_for=request.POST["used_for"],
            image=request.FILES["image"],
            category=request.POST["category"],
            is_edible="is_edible" in request.POST,
        )
        plant.countries.set(request.POST.getlist("countries"))
        return redirect("plants:all")

    context = {
        "categories": Plant.CategoryChoices.choices,
        "countries": Country.objects.all().order_by("name"),
    }
    return render(request, "plants/add_plant.html", context)

def plant_detail_view(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)

    if request.method == "POST":
        Comment.objects.create(
            plant=plant,
            full_name=request.POST["full_name"],
            content=request.POST["content"],
        )
        return redirect("plants:detail", plant_id=plant.id)

    comments = plant.comments.all().order_by("-created_at")
    related_plants = Plant.objects.filter(category=plant.category).exclude(id=plant.id)[:3]

    context = {
        "plant": plant,
        "comments": comments,
        "related_plants": related_plants,
    }
    return render(request, "plants/plant_detail.html", context)

def update_plant_view(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)

    if request.method == "POST":
        plant.name = request.POST["name"]
        plant.about = request.POST["about"]
        plant.used_for = request.POST["used_for"]
        plant.category = request.POST["category"]
        plant.is_edible = "is_edible" in request.POST

        if "image" in request.FILES:
            plant.image.delete(save=False)
            plant.image = request.FILES["image"]

        plant.save()
        plant.countries.set(request.POST.getlist("countries"))
        return redirect("plants:detail", plant_id=plant.id)

    context = {
        "plant": plant,
        "categories": Plant.CategoryChoices.choices,
        "countries": Country.objects.all().order_by("name"),
        "selected_ids": list(plant.countries.values_list("id", flat=True)),
    }
    return render(request, "plants/update_plant.html", context)

def delete_plant_view(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)

    if request.method == "POST":
        plant.delete()
        return redirect("plants:all")

    return redirect("plants:detail", plant_id=plant.id)

def search_view(request):
    query = request.GET.get("q", "").strip()
    plants = []

    if query:
        plants = Plant.objects.filter(name__icontains=query).order_by("-created_at")

    context = {
        "plants": plants,
        "query": query,
    }
    return render(request, "plants/search.html", context)

def add_country_view(request):
    if request.method == "POST":
        Country.objects.create(
            name=request.POST["name"],
            flag=request.FILES["flag"],
        )
        return redirect("plants:new_country")

    countries = Country.objects.all().order_by("name")
    return render(request, "plants/add_country.html", {"countries": countries})

def country_plants_view(request, country_id):
    country = get_object_or_404(Country, id=country_id)
    plants = country.plants.all().order_by("-created_at")

    return render(request, "plants/country_plants.html", {
        "country": country,
        "plants": plants,
    })