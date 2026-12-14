enum ASH_EVehiclePlace
{
	TOWN,
	MILITARY,
	AIR,
	WATER
}

class ASH_VehicleTable
{
	static const ref array<string> ENTRIES = {
		"Car|{128253A267BE9424}Prefabs/Vehicles/Wheeled/S105/S105_randomized.et|TOWN|4",
		"Old Hatchback|{6303FEB76E4B719A}Prefabs/Vehicles/Wheeled/T601/T601_beige.et|TOWN|0.6",
		"Old Hatchback|{18DB666895492297}Prefabs/Vehicles/Wheeled/T601/T601_blue.et|TOWN|0.6",
		"Old Hatchback|{9A40C9D2689EE151}Prefabs/Vehicles/Wheeled/T601/T601_green.et|TOWN|0.6",
		"Old Hatchback|{F69FB3BEBCF96315}Prefabs/Vehicles/Wheeled/T601/T601_grey.et|TOWN|0.6",
		"Old Hatchback|{D6D6234A989BE564}Prefabs/Vehicles/Wheeled/T601/T601_orange.et|TOWN|0.6",
		"Lada|{5E696DD4888CE406}Prefabs/Vehicles/Wheeled/V2101/V2101_beige.et|TOWN|0.5",
		"Lada|{1846AF973412368A}Prefabs/Vehicles/Wheeled/V2101/V2101_darkBlue.et|TOWN|0.5",
		"Lada|{1B416443AC87C8C2}Prefabs/Vehicles/Wheeled/V2101/V2101_darkRed.et|TOWN|0.5",
		"Lada|{1B416443AC87C8C1}Prefabs/Vehicles/Wheeled/V2101/V2101_green.et|TOWN|0.5",
		"Lada|{6F97E3363DB4BC2E}Prefabs/Vehicles/Wheeled/V2101/V2101_lightBlue.et|TOWN|0.5",
		"Lada|{AE99BC6F557A648F}Prefabs/Vehicles/Wheeled/V2101/V2101_white.et|TOWN|0.5",
		"Lada|{02582024FDD52845}Prefabs/Vehicles/Wheeled/V2101/V2101_yellow.et|TOWN|0.5",
		"S1203|{49C909AFD66E90A1}Prefabs/Vehicles/Wheeled/S1203/S1203_transport_randomized.et|TOWN|1.5",
		"S1203 Cargo|{5729759DD092B0F7}Prefabs/Vehicles/Wheeled/S1203/S1203_cargo_randomized.et|TOWN|1",
		"Buhanka|{C7CE8044B5E301F5}Prefabs/Vehicles/Wheeled/UAZ452/UAZ452_transport_CIV_randomized.et|TOWN|1.5",
		"Buhanka Cargo|{767D49C35F87DC1A}Prefabs/Vehicles/Wheeled/UAZ452/UAZ452_cargo_CIV_randomized.et|TOWN|1",
		"Buhanka Ambulance|{43C4AF1EEBD001CE}Prefabs/Vehicles/Wheeled/UAZ452/UAZ452_ambulance.et|TOWN|0.4",
		"UAZ (White)|{57A441224AC02CF3}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469_covered_CIV_Randomized.et|TOWN|1.5",
		"UAZ (Open)|{1B0D46B41C50873D}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469_uncovered_CIV_Randomized.et|TOWN|0.8",
		"Ural (Civil)|{EEAC3A94929A2B55}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320_transport_CIV_randomized.et|TOWN|0.6",
		"Ural (Civil 2)|{F66EAD0D2016B6BA}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320_transport_covered_CIV_blue.et|TOWN|0.4",
		"Fuel Truck|{DCAF0585D17B917A}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320_tanker_CIV_randomized.et|TOWN|0.3",
		"Scrap Buggy|{5C2E8B1D7A4F3962}Prefabs/Vehicles/Ashfall/ASH_ScrapBuggyOrigins.et|TOWN|2.5",
		"Bathmobile|{992EDA3BBE21EE4B}Prefabs/Vehicles/Ashfall/ASH_Bathmobile.et|TOWN|0.4",
		"Gatling Capri 69|{A83A7F82274D40AD}Prefabs/Vehicles/Ashfall/ASH_GatlingCapri.et|TOWN|0.4",
		"Scrap Buggy (Dune)|{92F78B045E29FE07}Prefabs/Vehicles/Ashfall/ASH_ScrapBuggy.et|TOWN|1",
		"UAZ|{259EE7B78C51B624}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469.et|MILITARY|2",
		"UAZ MG|{0B4DEA8078B78A9B}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469_PKM.et|MILITARY|0.4",
		"Military Offroad|{F649585ABB3706C4}Prefabs/Vehicles/Wheeled/M151A2/M151A2.et|MILITARY|1.5",
		"Military Offroad (Bench)|{47D94E1193A88497}Prefabs/Vehicles/Wheeled/M151A2/M151A2_transport.et|MILITARY|1",
		"Offroad MG|{F6B23D17D5067C11}Prefabs/Vehicles/Wheeled/M151A2/M151A2_M2HB.et|MILITARY|0.3",
		"HMMWV|{B55C6990A6A9411B}Prefabs/Vehicles/Wheeled/M998/M998_covered.et|MILITARY|1",
		"HMMWV (Open)|{5674FAEB9AB7BDD0}Prefabs/Vehicles/Wheeled/M998/M998_uncovered.et|MILITARY|0.8",
		"HMMWV US|{4A71F755A4513227}Prefabs/Vehicles/Wheeled/M998/M1025.et|MILITARY|0.8",
		"HMMWV MG|{3EA6F47D95867114}Prefabs/Vehicles/Wheeled/M998/M1025_armed_M2HB.et|MILITARY|0.15",
		"V3S|{D9B91FAB817A6033}Prefabs/Vehicles/Wheeled/Ural4320/Ural4320_transport_covered.et|MILITARY|0.8",
		"Utility Truck|{81FDAD5EB644CC3D}Prefabs/Vehicles/Wheeled/M923A1/M923A1_transport_covered.et|MILITARY|0.6",
		"Praga Copter|{2407582155DFC529}Prefabs/Vehicles/Ashfall/ASH_PragaCopter.et|AIR|1",
		"UH-1H|{70BAEEFC2D3FEE64}Prefabs/Vehicles/Helicopters/UH1H/UH1H.et|AIR|1",
		"UH-1H (Civil)|{7A29940A71EF5F5C}Prefabs/Vehicles/Helicopters/UH1H/UH1H_civ_livery_v1.et|AIR|0.6",
		"UH-1H MG|{DDDD9B51F1234DF3}Prefabs/Vehicles/Helicopters/UH1H/UH1H_armed.et|AIR|0.15",
		"Mi-17c|{AB9ED3A33EE1B630}Prefabs/Vehicles/Helicopters/Mi8MT/Mi8MT_unarmed_civ_blue.et|AIR|0.4",
		"Mi-17c|{8175FCADFA2FB904}Prefabs/Vehicles/Helicopters/Mi8MT/Mi8MT_unarmed_civ_red.et|AIR|0.4",
		"Mi-17|{DF5CCB7C0FF049F4}Prefabs/Vehicles/Helicopters/Mi8MT/Mi8MT_unarmed_transport.et|AIR|0.5",
		"Mi-171Sh|{7BD282AF716ED639}Prefabs/Vehicles/Helicopters/Mi8MT/Mi8MT_armed.et|AIR|0.1"
	};
}
