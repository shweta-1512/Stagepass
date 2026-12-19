from core.models import Category, Event
from django.utils.timezone import localtime
from datetime import timedelta

rows = [
    (
        "Afterglow Festival",
        "Music",
        "Palace Grounds",
        1499,
        "1470229722913-7c0e2dbbafd3",
        "Dance under the open sky with three live electronic acts and a sunset DJ set. Gates open one hour before the first set.",
    ),
    (
        "Clay & Coffee",
        "Workshops",
        "Indiranagar Studio",
        850,
        "https://images.unsplash.com/photo-1564661637576-5e8123be07e6?auto=format&fit=crop&w=1400&q=82",
        "Shape a hand-built mug with a local potter. Clay, firing and coffee are included.",
    ),
    (
        "The Sunday Run",
        "Sports",
        "Cubbon Park",
        350,
        "1552674605-db6ffd4facb5",
        "Join a friendly five-kilometre loop through the park. Meet at the library entrance.",
    ),
    (
        "Indie Nights",
        "Music",
        "The Courtyard",
        699,
        "1501386761578-eac5c94b800a",
        "Hear two independent bands perform stripped-back sets in an intimate courtyard.",
    ),
    (
        "A Table for Twelve",
        "Food",
        "Church Street",
        1200,
        "1414235077428-338989a2e8c0",
        "Share a seasonal tasting menu at a communal table with the chef.",
    ),
    (
        "City in Focus",
        "Workshops",
        "MG Road",
        500,
        "1452587925148-ce544e77e70d",
        "Bring your camera or phone for a guided street photography walk.",
    ),
    (
        "Open Air Cinema",
        "Film",
        "Lakeside Lawn",
        450,
        "https://www.rnz.de/cms_media/module_img/1420/710269_1_detail_image_6ab2f21f974c2a19.jpg",
        "Settle in for a screening of independent short films followed by a director discussion.",
    ),
]
for i, (name, cat, place, price, img, desc) in enumerate(rows):
    Event.objects.get_or_create(
        title=name,
        defaults=dict(
            category=Category.objects.get_or_create(name=cat)[0],
            venue=place + ", Bengaluru",
            price=price,
            image=img if img.startswith("https://") else "https://images.unsplash.com/photo-"
            + img
            + "?auto=format&fit=crop&w=1400&q=82",
            description=desc,
            capacity=[800, 24, 200, 150, 12, 20, 90][i],
            starts=(localtime() + timedelta(days=4 + 3 * i)).replace(
                hour=[18, 11, 6, 19, 20, 16, 19][i], minute=30, second=0, microsecond=0
            ),
        ),
    )

# Additional sample listings. Existing events and bookings stay unchanged.
from django.db import transaction

extra_events = [
    (
        "Street Food Social", "Food", "Jayanagar Market Court", 399,
        "1601050690597-df0568f70950",
        "Taste four small plates from local stalls, from crispy dosa bites to spicy chaat. Your pass includes one lime soda.",
        120, 1, 18,
    ),
    (
        "Breakfast & Filter Coffee", "Food", "Basavanagudi Garden Cafe", 299,
        "https://img.pikbest.com/photo/20250616/traditional-south-indian-breakfast-of-idli-chutney-and-filter-coffee_11760345.jpg%21sw800",
        "Compare two filter coffee blends over a South Indian breakfast. Includes mini idlis, chutney and a brewing demonstration.",
        32, 2, 9,
    ),
    (
        "Acoustic Sunset", "Music", "Koramangala Terrace", 499,
        "1510915361894-db8b60106cb1",
        "Two singer-songwriters share original songs and the stories behind them. Stay for the audience request round.",
        80, 3, 17,
    ),
    (
        "Badminton Doubles Mixer", "Sports", "HSR Indoor Courts", 350,
        "1626224583764-f87db24ac4ea",
        "Join rotating doubles games with players of similar experience. Bring indoor shoes and a racket. Shuttles are provided.",
        32, 3, 8,
    ),
    (
        "Animation After Hours", "Film", "Indiranagar Screening Room", 250,
        "https://i.etsystatic.com/58110704/r/il/2241a6/6815115774/il_fullxfull.6815115774_7g20.jpg",
        "Watch a programme of animated shorts and see how storyboards become finished scenes in a live artist demo.",
        65, 5, 19,
    ),
    (
        "Watercolour Postcards", "Workshops", "Whitefield Art Loft", 650,
        "https://kennaelizabethart.com/cdn/shop/collections/IMG_2865_3.jpg?v=1741803062",
        "Paint two Bengaluru street scenes with a guided colour mixing exercise. Paper, brushes and paints are included.",
        18, 6, 15,
    ),
    (
        "Pizza From Scratch", "Food", "Domlur Kitchen Studio", 899,
        "1513104890138-7c749659a591",
        "Stretch your own dough, build a tomato sauce and bake a personal pizza. Vegetarian toppings are available.",
        20, 7, 12,
    ),
    (
        "Documentary Club", "Film", "Ulsoor Community Hall", 199,
        "1478720568477-152d9b164e26",
        "Explore urban wildlife through two short documentaries followed by a moderated audience discussion.",
        70, 9, 16,
    ),
    (
        "Park Yoga & Stretch", "Sports", "JP Nagar Garden", 199,
        "1544367567-0f2fcb009e0b",
        "A gentle outdoor session with guided breathing, standing stretches and a cooldown. Bring your own mat and water.",
        40, 10, 7,
    ),
    (
        "Chocolate Tasting Room", "Food", "Lavelle Road Dessert Bar", 750,
        "1511381939415-e44015466834",
        "Sample five single-origin chocolates and compare flavour notes with a chocolatier. Includes a small take-home bar.",
        24, 11, 16,
    ),
    (
        "Jazz Under the Lights", "Music", "Richmond Town Music Hall", 799,
        "1511192336575-5a79af67a629",
        "Hear a live trio move from classic jazz standards to improvised pieces in two sets with a short interval.",
        95, 13, 19,
    ),
    (
        "Candle Making Studio", "Workshops", "Malleshwaram Makers Space", 699,
        "1603006905003-be475563bc59",
        "Blend a fragrance and pour a soy wax candle with an instructor. Take home your candle in a reusable glass jar.",
        16, 15, 14,
    ),
    (
        "Five-a-Side Football", "Sports", "Bellandur Turf", 450,
        "1574629810360-7efbbe195018",
        "Sign up individually for a friendly mini tournament. Teams are formed at check-in. Bring turf shoes and shin guards.",
        30, 16, 8,
    ),
    (
        "Retro Movie Matinee", "Film", "Sadashivanagar Cinema Club", 299,
        "1440404653325-ab127d49abc1",
        "Enjoy a classic comedy screening with a short introduction to the film and a post-show trivia round.",
        80, 17, 14,
    ),
    (
        "The Last Metro Home", "Film", "Koramangala Mini Theatre", 249,
        "https://images.unsplash.com/photo-1743319845489-9282ea2b9a11?auto=format&fit=crop&w=1400&q=82",
        "A Kannada mystery with English subtitles. A photographer finds a roll of film on the last train and follows its clues across Bengaluru. Runtime 105 minutes.",
        90, 2, 20,
    ),
    (
        "Monsoon Letters", "Film", "Indiranagar Picture House", 299,
        "https://res.cloudinary.com/jerrick/image/upload/c_scale%2Cf_jpg%2Cq_auto/6877a03ce32929001d37fa97.png",
        "A Marathi family drama with English subtitles. Two sisters return to their coastal hometown and uncover a summer of secrets in their grandmother's letters. Runtime 112 minutes.",
        75, 10, 16,
    ),
    (
        "Campus Diaries Season 2", "Film", "Campus Film Club (Demo)", 149,
        "https://i.ytimg.com/vi/KVUbhSwcqEc/maxresdefault.jpg",
        "Demo screening | Hindi web series | Season 2 premiered on 18 November 2026. Six students at Excel University juggle new friendships, romance and the chaos of college life. This sample event is for testing bookings only.",
        60, 9, 17,
    ),
    (
        "Eetha", "Film", "City Cinema (Demo)", 249,
        "https://i.ytimg.com/vi/OXS4CaoyWkY/maxresdefault.jpg",
        "Demo screening | Eetha released on 4 December 2026. Directed by Laxman Utekar and starring Shraddha Kapoor and Randeep Hooda. This listing is for testing bookings only.",
        100, 8, 19,
    ),
]


@transaction.atomic
def add_sample_events():
    today = localtime()
    added = 0
    for title, category, venue, price, photo, description, seats, days, hour in extra_events:
        if Event.objects.filter(title=title).exists():
            continue
        Event.objects.create(
            title=title,
            category=Category.objects.get_or_create(name=category)[0],
            venue=venue + ", Bengaluru",
            price=price,
            image=photo if photo.startswith("https://") else f"https://images.unsplash.com/photo-{photo}?auto=format&fit=crop&w=1400&q=82",
            description=description,
            capacity=seats,
            starts=(today + timedelta(days=days)).replace(
                hour=hour, minute=0, second=0, microsecond=0
            ),
        )
        added += 1
    return added


print("Sample events added", add_sample_events())
