"""Figure S3 (Experiment 3): the atlas of figures/atlas.py with settings ranked by the mixture TV.

    python -m supplementary.figures.atlas_s3
"""
from figures import atlas, style as ps

OUT = ps.ROOT / 'supplementary' / 'figures'


if __name__ == '__main__':
    ps.style()
    print('S3', ps.save(atlas.build('S3'), OUT, 'Figure_S3'))
