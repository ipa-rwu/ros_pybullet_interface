from setuptools import setup

setup(
    name='ros_pybullet_interface',
    version='2.0.0',
    packages=['rpbi'],
    package_dir={'': 'src'},
    install_requires=['setuptools'],
    zip_safe=True,
)
