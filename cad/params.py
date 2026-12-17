"""
Parametric dimensions (in millimeters) for the Modular Floor Lamp
designed for MakerWorld Model 1018026 (18cm Lantern Shade) + IKEA HAVSRIS (804.900.52).

Edit any value here and re-run `make all` to regenerate STEP, STL, FCStd, and previews.
"""

# ---------------------------------------------------------------------------
# Printer Envelope (Bambu Lab P2S: 256 x 256 x 256 mm)
# ---------------------------------------------------------------------------
PRINTER_BED_XY = 256.0
PRINTER_MAX_Z = 256.0

# ---------------------------------------------------------------------------
# Hollow Shaft & Wide-Bore Cord Pass-Through (Option B)
# ---------------------------------------------------------------------------
SHAFT_OD = 50.0              # Outer diameter of the column (stiff & architectural)
SHAFT_MID_ID = 41.6          # Internal bore along middle span (4.2 mm wall saves ~35% filament)
BORE_DIAMETER = 36.0         # Minimum clear bore everywhere (passes HAVSRIS US plug + inline switch)
SHAFT_NET_HEIGHT = 215.0     # Net height added per modular segment (7x => ~163 cm shade base)
SHAFT_EDGE_BEVEL = 1.0       # Clean 45-deg shadow-line bevel at segment mating shoulders

# ---------------------------------------------------------------------------
# Coarse Support-Free Printable Thread (M44 x 5.0, exact 45-deg flanks)
# ---------------------------------------------------------------------------
THREAD_PITCH = 5.0           # Coarse 5 mm pitch: exact 45-deg flanks, strong, zero supports
THREAD_DEPTH = 1.5           # Radial depth of thread profile
THREAD_MALE_CREST_FLAT = 0.6 # Axial width of male crest flat
THREAD_MALE_ROOT_D = 41.0    # Male root dia (2.5 mm solid wall over 36.0 mm bore)
THREAD_MALE_MAJOR_D = 44.0   # Male crest dia (41.0 + 2*1.5)
THREAD_CLEARANCE = 0.30      # Uniform radial & normal flank clearance for FDM printing
THREAD_MALE_LENGTH = 26.0    # Total height of male tenon above mating shoulder (~5 full turns)
THREAD_RELIEF_HEIGHT = 2.0   # Unthreaded relief collar at base of male tenon for flush shoulder seating
THREAD_LEAD_CHAMFER = 2.0    # 45-deg feathered lead-in on male thread ridge tip
THREAD_TENON_TIP_CHAMFER = 1.0  # Outer tip chamfer on male tenon core (leaves 1.0 mm flat top rim)
THREAD_BORE_TOP_CHAMFER = 0.5   # Inner bore chamfer at top of male tenon
THREAD_FEMALE_DEPTH = 28.5   # Depth of female pocket (> male length so outer shoulders tighten flush)
THREAD_ENTRY_CHAMFER = 1.5   # 45-deg entry chamfer on female opening

# ---------------------------------------------------------------------------
# Screw-Storage Weighted Base (Top-Opening, Clean Flush Half-Moon Lids)
# ---------------------------------------------------------------------------
BASE_OD = 244.0              # Fits 256 mm P2S bed with 6 mm margin on every side
BASE_HEIGHT = 68.0           # Outer drum height
BASE_COLLAR_HEIGHT = 4.0     # Subtle 50 mm OD step above lids where first shaft seats (shoulder @ Z=72)
BASE_BOTTOM_CHAMFER = 4.0    # Subtle bottom shadow-reveal chamfer
BASE_TOP_BEVEL = 1.2         # Crisp top rim bevel
BASE_OUTER_WALL = 5.5        # Structural perimeter wall thickness
BASE_RIM_BEZEL = 2.5         # Flush outer bezel width around recessed lids (r = 119.5..122.0)
BASE_FLOOR_THICKNESS = 12.0  # Solid floor thickness (leaves 3.5 mm solid barrier over 8.5 mm cord channel)
BASE_HUB_OD = 68.0           # Central hub diameter supporting the inner edge of the lids
BASE_DIVIDER_COUNT = 6       # 6 radial compartments (3 under each half-moon lid)
BASE_DIVIDER_THICK = 3.5     # Radial divider & structural gusset thickness
BASE_BIN_SCOOP_CHAMFER = 5.0 # Bottom perimeter chamfer inside bins for easy screw scooping

# Underside Cord Exit Channel (open bottom U-channel from center bore to rear edge)
CORD_CHANNEL_WIDTH = 10.0    # Accommodates thick textile/PVC HAVSRIS cord easily
CORD_CHANNEL_DEPTH = 8.5     # Recessed into the 12.0 mm floor so base sits completely flat
CORD_CLIP_PINCH = 1.0        # Small retaining nubs on each side at bottom edge (8.0 mm snap-in opening)

# Rubber/Felt Foot Pad Recesses on Underside
FOOT_PAD_COUNT = 6
FOOT_PAD_DIAMETER = 20.5     # Fits standard 3/4" (19-20 mm) stick-on felt/silicone pads
FOOT_PAD_DEPTH = 1.0
FOOT_PAD_RING_RADIUS = 102.0

# Flush Half-Moon Lids (print 2x identical parts)
LID_THICKNESS = 5.0          # Flush with BASE_HEIGHT (rests on dividers & shelves at Z=63.0)
LID_CLEARANCE = 0.40         # Radial & seam clearance for easy lift-out without binding
LID_INNER_LIP_DEPTH = 2.0    # Subtle underside alignment rib depth to prevent lid sliding
LID_INNER_LIP_THICK = 2.4    # Alignment rib radial thickness
LID_PULL_WIDTH = 26.0        # Minimalist recessed finger-lift slot width near outer rim
LID_PULL_DEPTH = 10.0        # Finger-lift slot radial depth

# ---------------------------------------------------------------------------
# Top Connector (Shaft -> IKEA HAVSRIS E26 Socket -> Model 1018026 + 959771)
# ---------------------------------------------------------------------------
TOP_CONN_OD = 52.0           # Subtle flared lamp neck OD
TOP_CONN_HEIGHT = 66.0       # Total height of top connector
TOP_SOCKET_CRADLE_ID = 41.8  # Inner diameter for HAVSRIS E26 lower socket body (verify with test gauge!)
TOP_SOCKET_CRADLE_DEPTH = 24.0  # Depth of socket seat from top face
TOP_CRUSH_RIB_COUNT = 3      # 3 gentle centering ribs inside socket cup
TOP_CRUSH_RIB_HEIGHT = 0.35  # Radial protrusion per rib (~41.1 mm effective grip dia)
TOP_CRUSH_RIB_WIDTH = 2.5
TOP_SET_SCREW_DIA = 2.85     # Optional M3 self-tapping anti-spin set-screw holes (2x opposite)

# ---------------------------------------------------------------------------
# Quick-Print Fit-Test Kit
# ---------------------------------------------------------------------------
TEST_STUB_BODY_HEIGHT = 8.0  # Grip base below male/female test threads
TEST_GAUGE_THICKNESS = 12.0  # Height of HAVSRIS bore + socket stepped fit gauge
TEST_SOCKET_SIZES = (40.5, 41.8, 43.0)  # 3 socket diameters to test against physical HAVSRIS socket

# ---------------------------------------------------------------------------
# Mesh Export Quality
# ---------------------------------------------------------------------------
STL_LINEAR_DEFLECTION = 0.05
STL_ANGULAR_DEFLECTION = 0.15
