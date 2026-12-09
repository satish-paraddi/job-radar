from companies.adapters.lever import make_lever_company

# lifeatspotify.com lists jobs from Spotify's Lever board.
COMPANY = make_lever_company(slug="spotify", display_name="Spotify", site="spotify")
